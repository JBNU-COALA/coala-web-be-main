package com.example.coalawebbackend.common.response;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

class LikeResponseTest {
    @Test void sharedResponsePreservesTheExistingJsonContract() {
        var mapper = JsonMapper.builder().build();
        assertThat(mapper.readTree(mapper.writeValueAsString(LikeResponse.of(true, 7))))
                .isEqualTo(mapper.readTree("{\"liked\":true,\"likeCount\":7}"));
        assertThat(mapper.readTree(mapper.writeValueAsString(LikeResponse.of(false, 0))))
                .isEqualTo(mapper.readTree("{\"liked\":false,\"likeCount\":0}"));
    }
}
