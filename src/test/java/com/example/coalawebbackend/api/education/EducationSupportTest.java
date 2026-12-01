package com.example.coalawebbackend.api.education;

import static org.junit.jupiter.api.Assertions.*;

import java.time.Duration;
import java.util.List;
import org.junit.jupiter.api.Test;

class EducationSupportTest {
    @Test void acceptsOrdinaryRelativeAssetNames() {
        for (String name : List.of("task.txt", "files/task.txt", "files/한글 이름.txt", ".hidden", "files/a..b")) {
            assertTrue(EducationSupport.safeFileName(name), name);
        }
    }

    @Test void rejectsUnsafeCharactersAndPathSegments() {
        assertFalse(EducationSupport.safeFileName(null));
        for (String name : List.of("", "/task.txt", "files/", "files//task.txt", ".", "..", "files/./task.txt",
                "files/../task.txt", "files\\task.txt", "task?.txt", "task#.txt", "task%.txt", "task\0.txt")) {
            assertFalse(EducationSupport.safeFileName(name), name);
        }
    }

    @Test void lineTerminatorsCannotHideForbiddenCharacters() {
        for (String separator : List.of("\n", "\r", "\u0085", "\u2028", "\u2029")) {
            assertFalse(EducationSupport.safeFileName("files/task" + separator + ".txt"));
            for (String forbidden : List.of("\\", "?", "#", "%", "\0")) {
                assertFalse(EducationSupport.safeFileName("files/task" + forbidden + separator + ".txt"));
                assertFalse(EducationSupport.safeFileName("files/task" + separator + forbidden + ".txt"));
            }
        }
    }

    @Test void longRejectPathsDoNotBacktrack() {
        String repeatedForbidden = "?".repeat(32768) + "\u2028";
        String longSafePrefix = "a".repeat(32768) + "\u2028";
        assertTimeout(Duration.ofSeconds(2), () -> {
            assertFalse(EducationSupport.safeFileName(repeatedForbidden));
            assertFalse(EducationSupport.safeFileName(longSafePrefix));
            assertTrue(EducationSupport.safeFileName("a".repeat(32768)));
        });
    }
}
