package com.example.coalawebbackend.infra.scheduler;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.*;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import javax.sql.DataSource;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class ClusterJobLockTest {
    private final DataSource source = mock(DataSource.class);
    private final Connection connection = mock(Connection.class);
    private final PreparedStatement statement = mock(PreparedStatement.class);
    private final ResultSet result = mock(ResultSet.class);
    private final Runnable action = mock(Runnable.class);
    private final ClusterJobLock lock = new ClusterJobLock(source);

    @BeforeEach
    void prepare() throws Exception {
        when(source.getConnection()).thenReturn(connection);
        when(connection.prepareStatement(anyString())).thenReturn(statement);
        when(statement.executeQuery()).thenReturn(result);
        when(result.next()).thenReturn(true);
    }

    @Test
    void skipsWorkOwnedByAnotherReplica() throws Exception {
        when(result.getBoolean(1)).thenReturn(false);
        lock.run(1, action);
        verify(action, never()).run();
        verify(connection).rollback();
        verify(connection).close();
    }

    @Test
    void releasesTransactionBeforeReturningConnectionToPool() throws Exception {
        when(result.getBoolean(1)).thenReturn(true);
        lock.run(1, action);
        var order = inOrder(connection, statement, action);
        order.verify(connection).setAutoCommit(false);
        order.verify(statement).setInt(1, 1);
        order.verify(action).run();
        order.verify(connection).rollback();
        order.verify(connection).close();
    }

    @Test
    void releasesLockWhenWorkFails() throws Exception {
        when(result.getBoolean(1)).thenReturn(true);
        doThrow(new IllegalArgumentException("fixture")).when(action).run();
        assertThrows(IllegalArgumentException.class, () -> lock.run(1, action));
        verify(connection).rollback();
        verify(connection).close();
    }
}
