from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import CustomUser, UserProfile, Favorite, CulturalSite, Review, VisitedSite


from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        if self.user.is_deleted:
            raise AuthenticationFailed('This user is deleted.', code='authorization')

        return data


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email','first_name', 'last_name',  'password', 'is_deleted', 'is_staff']

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['current_location_lat', 'current_location_lon']

class CustomUserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_deleted']
        read_only_fields = ['id', 'is_deleted']   
       

class CustomUserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(source='userprofile')

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_deleted', 'profile']        

class CulturalSiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CulturalSite
        fields = '__all__'                

class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['id', 'user', 'cultural_site']
        read_only_fields = ['user']


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    class Meta:
        model = Review
        fields = ['id', 'site', 'user', 'rating', 'comment', 'created_at']        


class VisitedSiteSerializer(serializers.ModelSerializer):
    cultural_site = CulturalSiteSerializer()

    class Meta:
        model = VisitedSite
        fields = ['id', 'cultural_site', 'visited_at']        
