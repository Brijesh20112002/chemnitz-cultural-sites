from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CulturalSiteViewSet, UserProfileViewSet, RegisterView, FavoriteViewSet, AdminDashboardView, RestoreUserView, MeView, SoftDeletedUsersView, CustomUserViewSet, CustomUserSoftDeleteViewSet, ReviewViewSet, UserLocationUpdateView, CurrentUserView, UserUpdateView, UserProfileUpdateView, ChangePasswordView, CustomTokenObtainPairView, VisitedSiteViewSet
from rest_framework_simplejwt.views import TokenRefreshView

router = DefaultRouter()
router.register('sites', CulturalSiteViewSet)
router.register('profiles', UserProfileViewSet)
router.register('favorites', FavoriteViewSet)
router.register('users', CustomUserViewSet, basename='user')
router.register('delete-user', CustomUserSoftDeleteViewSet, basename='user-soft-delete')
router.register('reviews', ReviewViewSet)
router.register('visited-sites', VisitedSiteViewSet, basename='visitedsite')

urlpatterns = [
    path('', include(router.urls)),
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', RegisterView.as_view(), name='register'),
    path('admin/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('restore-user/<int:user_id>/', RestoreUserView.as_view(), name='restore-user'),
    path('deleted-users/', SoftDeletedUsersView.as_view(), name='deleted-users'),
    path('user/me/', MeView.as_view(), name='me'),
    path('user/update-location/', UserLocationUpdateView.as_view(), name='update-location'),
    path('current-user/', CurrentUserView.as_view(), name='current-user'),
    path('user/<int:pk>/', UserUpdateView.as_view(), name='update-user'),
    path('profiles/<int:user_id>/', UserProfileUpdateView.as_view(), name='update-profile'),
    path('user/change-password/', ChangePasswordView.as_view(), name='change-password'),
]
