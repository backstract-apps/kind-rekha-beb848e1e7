from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminActions(BaseModel):
    admin_user_id: int
    action_type: str
    target_type: str
    target_id: int
    reason: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAdminActions(BaseModel):
    admin_user_id: int
    action_type: str
    target_type: str
    target_id: int
    reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: str
    slug: str
    icon_name: Optional[str]=None
    description: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    slug: str
    icon_name: Optional[str]=None
    description: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FeaturedCreators(BaseModel):
    user_id: int
    featured_by_user_id: int
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFeaturedCreators(BaseModel):
    user_id: int
    featured_by_user_id: int
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Interactions(BaseModel):
    user_id: int
    sample_id: int
    type: str
    content: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadInteractions(BaseModel):
    user_id: int
    sample_id: int
    type: str
    content: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PasswordResets(BaseModel):
    user_id: int
    reset_token: str
    expires_at_dt: Any
    used: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPasswordResets(BaseModel):
    user_id: int
    reset_token: str
    expires_at_dt: Any
    used: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    discord_username: Optional[str]=None
    gmail_address: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_banned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    discord_username: Optional[str]=None
    gmail_address: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_banned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SampleImages(BaseModel):
    sample_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSampleImages(BaseModel):
    sample_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Samples(BaseModel):
    creator_id: int
    category_id: int
    title: str
    description: Optional[str]=None
    preview_image_url: Optional[str]=None
    game: Optional[str]=None
    price: int
    contact_gmail: Optional[str]=None
    contact_discord: Optional[str]=None
    status: str
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSamples(BaseModel):
    creator_id: int
    category_id: int
    title: str
    description: Optional[str]=None
    preview_image_url: Optional[str]=None
    game: Optional[str]=None
    price: int
    contact_gmail: Optional[str]=None
    contact_discord: Optional[str]=None
    status: str
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSampleImages(BaseModel):
    sample_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSampleImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sample_id: int = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminActions(BaseModel):
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=50)
    target_type: str = Field(..., max_length=50)
    target_id: Union[int, float] = Field(...)
    reason: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    icon_name: Optional[str]=None
    description: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPasswordResets(BaseModel):
    user_id: Union[int, float] = Field(...)
    reset_token: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    used: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSamples(BaseModel):
    creator_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    description: Optional[str]=None
    preview_image_url: Optional[str]=None
    game: Optional[str]=None
    price: Union[int, float] = Field(...)
    contact_gmail: Optional[str]=None
    contact_discord: Optional[str]=None
    status: str = Field(..., max_length=20)
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSamplesId(BaseModel):
    id: str = Field(..., max_length=100)
    creator_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    description: Optional[str]=None
    preview_image_url: Optional[str]=None
    game: Optional[str]=None
    price: Union[int, float] = Field(...)
    contact_gmail: Optional[str]=None
    contact_discord: Optional[str]=None
    status: str = Field(..., max_length=20)
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    discord_username: Optional[str]=None
    gmail_address: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_banned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    discord_username: Optional[str]=None
    gmail_address: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_banned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFeaturedCreators(BaseModel):
    user_id: Union[int, float] = Field(...)
    featured_by_user_id: Union[int, float] = Field(...)
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    icon_name: Optional[str]=None
    description: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPasswordResetsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    reset_token: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    used: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInteractions(BaseModel):
    user_id: Union[int, float] = Field(...)
    sample_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    content: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInteractionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    sample_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    content: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFeaturedCreatorsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    featured_by_user_id: Union[int, float] = Field(...)
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminActionsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=50)
    target_type: str = Field(..., max_length=50)
    target_id: Union[int, float] = Field(...)
    reason: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSampleImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_sample_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPasswordResetsIdQueryParams(BaseModel):
    """Query parameter validation for get_password_resets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInteractionsIdQueryParams(BaseModel):
    """Query parameter validation for get_interactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminActionsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSamplesIdQueryParams(BaseModel):
    """Query parameter validation for get_samples_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSampleImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_sample_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFeaturedCreatorsIdQueryParams(BaseModel):
    """Query parameter validation for get_featured_creators_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSamplesIdQueryParams(BaseModel):
    """Query parameter validation for delete_samples_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInteractionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_interactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFeaturedCreatorsIdQueryParams(BaseModel):
    """Query parameter validation for delete_featured_creators_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminActionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePasswordResetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_password_resets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
