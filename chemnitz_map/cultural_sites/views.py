from rest_framework import viewsets, generics, mixins, permissions

from .models import CulturalSite, UserProfile, Favorite, CustomUser, Review, VisitedSite
from .serializers import CulturalSiteSerializer, UserProfileSerializer, FavoriteSerializer, UserSerializer, CustomUserSerializer, ReviewSerializer, VisitedSiteSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = CustomUserSerializer(request.user)
        return Response(serializer.data)

class UserUpdateView(generics.UpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CustomUser.objects.filter(id=self.request.user.id)

    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not user.check_password(old_password):
            return Response({"error": "Incorrect old password"}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        return Response({"success": "Password updated successfully"}, status=status.HTTP_200_OK)

    
class UserProfileUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, pk):
        try:
            profile = UserProfile.objects.get(user__id=pk)
        except UserProfile.DoesNotExist:
            return Response({'error': 'Profile not found.'}, status=status.HTTP_404_NOT_FOUND)

        if profile.user != request.user and not request.user.is_staff:
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = UserProfileSerializer(profile, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "is_superuser": user.is_superuser,
            "is_staff": user.is_staff,
        })

class AdminDashboardView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total_users = CustomUser.objects.count()
        active_users = CustomUser.objects.filter(is_deleted=False).count()
        deleted_users = CustomUser.objects.filter(is_deleted=True).count()

        return Response({
            "total_users": total_users,
            "active_users": active_users,
            "deleted_users": deleted_users
        })

class CustomUserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [IsAdminUser]


class CustomUserSoftDeleteViewSet(mixins.DestroyModelMixin,
                                  viewsets.GenericViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [IsAdminUser]

    def destroy(self, request, pk=None):
        try:
            user = self.get_object()
            if user.is_deleted:
                return Response({'detail': 'User is already deleted.'}, status=status.HTTP_400_BAD_REQUEST)

            user.is_deleted = True
            user.save()
            return Response({'detail': 'User soft deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
        except CustomUser.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
        

class CulturalSiteViewSet(viewsets.ModelViewSet):
    queryset = CulturalSite.objects.all()
    serializer_class = CulturalSiteSerializer

    def get_queryset(self):
        queryset = CulturalSite.objects.all()
        search = self.request.query_params.get('search')
        category = self.request.query_params.get('category')
        if search:
            queryset = queryset.filter(name__icontains=search)
        if category:
            queryset = queryset.filter(category__icontains=category)
        return queryset
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        response = Response(serializer.data)
        # response["Cache-Control"] = "public, max-age=3600"  # Cache for 1 hour
        return response

class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserProfile.objects.filter(user=self.request.user)

class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = UserSerializer

    def post(self, request, *args, **kwargs):
        data = request.data
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        lat = data.get('latitude')
        lon = data.get('longitude')

        if not email:
            return Response({'error': 'email is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not username or not password:
            return Response({'error': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)

        if CustomUser.objects.filter(username=username).exists():
            return Response({'error': 'Username already taken'}, status=status.HTTP_400_BAD_REQUEST)

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            email=email,
            first_name=first_name or '',
            last_name=last_name or '',
        )

        UserProfile.objects.create(
            user=user,
            current_location_lat=lat,
            current_location_lon=lon,
        )

        return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)

class SoftDeletedUsersView(generics.ListAPIView):    
    queryset = CustomUser.objects.filter(is_deleted=True)
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser] 

class RestoreUserView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, user_id):
        try:
            user = CustomUser.objects.get(id=user_id, is_deleted=True)
            user.is_deleted = False
            user.save()
            return Response({'message': 'User restored'}, status=200)
        except CustomUser.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)

    
class FavoriteViewSet(viewsets.ModelViewSet):
    queryset = Favorite.objects.none()
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = Review.objects.all()
        site_id = self.request.query_params.get('site')
        if site_id:
            queryset = queryset.filter(site_id=site_id)
        return queryset

    def perform_create(self, serializer):
        user = self.request.user
        site = serializer.validated_data.get('site')
        existing_review = Review.objects.filter(user=user, site=site).first()

        if existing_review:            
    
    
            existing_review.rating = serializer.validated_data['rating']
            existing_review.comment = serializer.validated_data['comment']
            existing_review.save()
        else:
            serializer.save(user=user)

     
class UserLocationUpdateView(generics.UpdateAPIView):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.userprofile     
    

class VisitedSiteViewSet(viewsets.ModelViewSet):
    serializer_class = VisitedSiteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return VisitedSite.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        user = request.user
        site_id = request.data.get("cultural_site")

        if not site_id:
            return Response({"error": "Missing cultural_site field."}, status=status.HTTP_400_BAD_REQUEST)
        
        if VisitedSite.objects.filter(user=user, cultural_site_id=site_id).exists():
            return Response({"detail": "Already marked as visited."}, status=status.HTTP_409_CONFLICT)

        visited = VisitedSite.objects.create(user=user, cultural_site_id=site_id)
        serializer = self.get_serializer(visited)
        return Response(serializer.data, status=status.HTTP_201_CREATED)