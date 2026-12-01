package com.example.coalawebbackend.common.response;

import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor(access = AccessLevel.PRIVATE)
public class LikeResponse {

    private final boolean liked;
    private final long likeCount;

    public static LikeResponse of(boolean liked, long likeCount) {
        return new LikeResponse(liked, likeCount);
    }
}
