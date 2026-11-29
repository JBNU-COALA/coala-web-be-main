package com.example.coalawebbackend.infra.scheduler;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import javax.sql.DataSource;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

/** Serialize shared-file maintenance across replicas, releasing the lock on failure or disconnect. */
@Component
@RequiredArgsConstructor
public class ClusterJobLock {
    private final DataSource dataSource;

    public void run(int job, Runnable action) {
        // A separate transaction owns only the lock; service methods retain their own transactions.
        try (Connection connection = dataSource.getConnection()) {
            connection.setAutoCommit(false);
            try {
                try (PreparedStatement statement = connection.prepareStatement(
                        "SELECT pg_try_advisory_xact_lock(1129270348, ?)")) {
                    statement.setInt(1, job);
                    try (ResultSet result = statement.executeQuery()) {
                        if (result.next() && result.getBoolean(1)) {
                            action.run();
                        }
                    }
                }
            } finally {
                connection.rollback();
            }
        } catch (SQLException exception) {
            throw new IllegalStateException("Cannot coordinate cluster maintenance", exception);
        }
    }
}
