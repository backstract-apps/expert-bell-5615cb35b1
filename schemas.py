from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChallengeSubmissions(BaseModel):
    challenge_id: Optional[Union[int, float]]=None
    post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadChallengeSubmissions(BaseModel):
    challenge_id: Optional[Union[int, float]]=None
    post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Challenges(BaseModel):
    title: str
    description: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    submission_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadChallenges(BaseModel):
    title: str
    description: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    submission_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Follows(BaseModel):
    follower_user_id: Optional[Union[int, float]]=None
    following_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFollows(BaseModel):
    follower_user_id: Optional[Union[int, float]]=None
    following_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_user_id: Optional[Union[int, float]]=None
    actor_user_id: Optional[Union[int, float]]=None
    notification_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    recipient_user_id: Optional[Union[int, float]]=None
    actor_user_id: Optional[Union[int, float]]=None
    notification_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Posts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: str
    caption: Optional[str]=None
    visibility: Optional[str]=None
    reaction_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPosts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: str
    caption: Optional[str]=None
    visibility: Optional[str]=None
    reaction_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reactions(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    reaction_type: str
    created_at_dt: Optional[Any]=None


class ReadReactions(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    reaction_type: str
    created_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReactions(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    reaction_type: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    reaction_type: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFollows(BaseModel):
    follower_user_id: Optional[Union[int, float]]=None
    following_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    follower_user_id: Optional[Union[int, float]]=None
    following_user_id: Optional[Union[int, float]]=None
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



class PostChallenges(BaseModel):
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    submission_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    submission_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=50)
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=50)
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPosts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=255)
    caption: Optional[str]=None
    visibility: Optional[str]=None
    reaction_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=255)
    caption: Optional[str]=None
    visibility: Optional[str]=None
    reaction_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostChallengeSubmissions(BaseModel):
    challenge_id: Optional[Union[int, float]]=None
    post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChallengeSubmissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    challenge_id: Optional[Union[int, float]]=None
    post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_user_id: Optional[Union[int, float]]=None
    actor_user_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_user_id: Optional[Union[int, float]]=None
    actor_user_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChallengeSubmissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_challenge_submissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChallengeSubmissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_challenge_submissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
