package com.example.coalawebbackend.api.services;

import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.api.services.service.MemberServiceCatalogService;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.memberservice.entity.MemberService;
import com.example.coalawebbackend.domain.memberservice.repository.MemberServiceRepository;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.User;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class MemberServiceCatalogServiceTest {

    @Mock
    private MemberServiceRepository memberServiceRepository;

    @Mock
    private PermissionService permissionService;

    @InjectMocks
    private MemberServiceCatalogService catalogService;

    @Test
    void ownerDeletesOwnService() {
        User owner = user(1L);
        MemberService service = serviceOwnedBy(owner);

        catalogService.deleteService(owner, "service-1");

        verify(memberServiceRepository).delete(service);
    }

    @Test
    void moderatorDeletesSomeoneElsesService() {
        User moderator = user(2L);
        MemberService service = serviceOwnedBy(user(1L));
        when(permissionService.canModerate(moderator)).thenReturn(true);

        catalogService.deleteService(moderator, "service-1");

        verify(memberServiceRepository).delete(service);
    }

    @Test
    void otherMemberCannotDelete() {
        User other = user(3L);
        serviceOwnedBy(user(1L));
        when(permissionService.canModerate(other)).thenReturn(false);

        assertThatThrownBy(() -> catalogService.deleteService(other, "service-1"))
                .isInstanceOf(CustomException.class)
                .extracting(error -> ((CustomException) error).getErrorCode())
                .isEqualTo(ErrorCode.ACCESS_DENIED);
        verify(memberServiceRepository, never()).delete(any(MemberService.class));
    }

    @Test
    void deletingMissingServiceIsNotFound() {
        when(memberServiceRepository.findById("missing")).thenReturn(Optional.empty());

        assertThatThrownBy(() -> catalogService.deleteService(user(1L), "missing"))
                .isInstanceOf(CustomException.class)
                .extracting(error -> ((CustomException) error).getErrorCode())
                .isEqualTo(ErrorCode.RESOURCE_NOT_FOUND);
    }

    private User user(Long id) {
        User user = mock(User.class);
        org.mockito.Mockito.lenient().when(user.getId()).thenReturn(id);
        return user;
    }

    private MemberService serviceOwnedBy(User owner) {
        MemberService service = mock(MemberService.class);
        when(service.getOwnerUser()).thenReturn(owner);
        when(memberServiceRepository.findById("service-1")).thenReturn(Optional.of(service));
        return service;
    }
}
