from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AchievementDefinitions(BaseModel):
    category: str
    title: str
    description: str
    icon_asset: Optional[str]=None
    unlock_condition_json: Optional[str]=None
    reward_coins: int
    reward_gems: int
    created_at_dt: Optional[Any]=None


class ReadAchievementDefinitions(BaseModel):
    category: str
    title: str
    description: str
    icon_asset: Optional[str]=None
    unlock_condition_json: Optional[str]=None
    reward_coins: int
    reward_gems: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Achievements(BaseModel):
    profile_id: int
    achievement_definition_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    profile_id: int
    achievement_definition_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AdEvents(BaseModel):
    profile_id: int
    ad_type: str
    reward_type: Optional[str]=None
    reward_amount: int
    level_id: Optional[Union[int, float]]=None
    completed: int
    shown_at_dt: Optional[Any]=None


class ReadAdEvents(BaseModel):
    profile_id: int
    ad_type: str
    reward_type: Optional[str]=None
    reward_amount: int
    level_id: Optional[Union[int, float]]=None
    completed: int
    shown_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyRewards(BaseModel):
    day_number: int
    reward_type: str
    reward_coins: int
    reward_gems: int
    reward_hints: int
    reward_label: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDailyRewards(BaseModel):
    day_number: int
    reward_type: str
    reward_coins: int
    reward_gems: int
    reward_hints: int
    reward_label: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EndlessModeRuns(BaseModel):
    profile_id: int
    puzzles_solved: int
    total_score: int
    final_difficulty_factor: float
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadEndlessModeRuns(BaseModel):
    profile_id: int
    puzzles_solved: int
    total_score: int
    final_difficulty_factor: float
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameSessions(BaseModel):
    profile_id: int
    level_id: int
    mode_type: str
    score: int
    base_score: int
    time_bonus: int
    accuracy_bonus: int
    combo_bonus: int
    time_taken_ms: int
    mistakes_count: int
    hints_used: int
    combo_streak: int
    outcome: str
    coins_earned: int
    gems_earned: int
    stars_earned: int
    played_at_dt: Optional[Any]=None


class ReadGameSessions(BaseModel):
    profile_id: int
    level_id: int
    mode_type: str
    score: int
    base_score: int
    time_bonus: int
    accuracy_bonus: int
    combo_bonus: int
    time_taken_ms: int
    mistakes_count: int
    hints_used: int
    combo_streak: int
    outcome: str
    coins_earned: int
    gems_earned: int
    stars_earned: int
    played_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IapProducts(BaseModel):
    product_key: str
    product_type: str
    label: str
    description: Optional[str]=None
    price_usd: float
    reward_coins: int
    reward_gems: int
    reward_hints: int
    grants_premium: int
    grants_remove_ads: int
    created_at_dt: Optional[Any]=None


class ReadIapProducts(BaseModel):
    product_key: str
    product_type: str
    label: str
    description: Optional[str]=None
    price_usd: float
    reward_coins: int
    reward_gems: int
    reward_hints: int
    grants_premium: int
    grants_remove_ads: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardSnapshots(BaseModel):
    profile_id: int
    display_name: str
    country_code: Optional[str]=None
    total_score: int
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_rank: str
    global_rank_position: Optional[Union[int, float]]=None
    snapshot_period: str
    snapshotted_at_dt: Optional[Any]=None


class ReadLeaderboardSnapshots(BaseModel):
    profile_id: int
    display_name: str
    country_code: Optional[str]=None
    total_score: int
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_rank: str
    global_rank_position: Optional[Union[int, float]]=None
    snapshot_period: str
    snapshotted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LevelRecords(BaseModel):
    profile_id: int
    level_id: int
    best_score: int
    best_time_ms: Optional[Union[int, float]]=None
    stars_earned: int
    mistakes_count: int
    hints_used: int
    completed_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLevelRecords(BaseModel):
    profile_id: int
    level_id: int
    best_score: int
    best_time_ms: Optional[Union[int, float]]=None
    stars_earned: int
    mistakes_count: int
    hints_used: int
    completed_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Levels(BaseModel):
    level_number: Optional[Union[int, float]]=None
    mode_type: str
    difficulty_band: str
    grid_size: int
    dot_pairs_json: Optional[str]=None
    time_limit_ms: int
    base_score: int
    hints_allowed: int
    is_endless_seed: int
    created_at_dt: Optional[Any]=None


class ReadLevels(BaseModel):
    level_number: Optional[Union[int, float]]=None
    mode_type: str
    difficulty_band: str
    grid_size: int
    dot_pairs_json: Optional[str]=None
    time_limit_ms: int
    base_score: int
    hints_allowed: int
    is_endless_seed: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationLogs(BaseModel):
    profile_id: int
    notification_type: str
    title: str
    body: str
    scheduled_for_dt: Optional[Any]=None
    delivered_at_dt: Optional[Any]=None
    opened: int
    created_at_dt: Optional[Any]=None


class ReadNotificationLogs(BaseModel):
    profile_id: int
    notification_type: str
    title: str
    body: str
    scheduled_for_dt: Optional[Any]=None
    delivered_at_dt: Optional[Any]=None
    opened: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerAvatarUnlocks(BaseModel):
    profile_id: int
    avatar_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadPlayerAvatarUnlocks(BaseModel):
    profile_id: int
    avatar_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerAvatars(BaseModel):
    asset_key: str
    label: str
    is_premium: int
    unlock_cost_coins: int
    unlock_cost_gems: int
    created_at_dt: Optional[Any]=None


class ReadPlayerAvatars(BaseModel):
    asset_key: str
    label: str
    is_premium: int
    unlock_cost_coins: int
    unlock_cost_gems: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerDailyRewardClaims(BaseModel):
    profile_id: int
    daily_reward_id: int
    day_number: int
    claimed_at_dt: Optional[Any]=None


class ReadPlayerDailyRewardClaims(BaseModel):
    profile_id: int
    daily_reward_id: int
    day_number: int
    claimed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerPowerUpInventory(BaseModel):
    profile_id: int
    power_up_id: int
    quantity: int
    updated_at_dt: Optional[Any]=None


class ReadPlayerPowerUpInventory(BaseModel):
    profile_id: int
    power_up_id: int
    quantity: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerPurchases(BaseModel):
    profile_id: int
    iap_product_id: int
    transaction_id: str
    amount_usd: float
    status: str
    purchased_at_dt: Optional[Any]=None


class ReadPlayerPurchases(BaseModel):
    profile_id: int
    iap_product_id: int
    transaction_id: str
    amount_usd: float
    status: str
    purchased_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerThemeUnlocks(BaseModel):
    profile_id: int
    theme_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadPlayerThemeUnlocks(BaseModel):
    profile_id: int
    theme_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PowerUps(BaseModel):
    key: str
    label: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    effect_duration_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPowerUps(BaseModel):
    key: str
    label: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    effect_duration_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    avatar_id: Optional[Union[int, float]]=None
    country_code: Optional[str]=None
    total_score: int
    current_rank: str
    coins: int
    gems: int
    stars: int
    games_played: int
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_streak_days: int
    last_played_date: Optional[str]=None
    reminder_enabled: int
    reminder_time: Optional[str]=None
    is_premium: int
    adaptive_difficulty_factor: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    avatar_id: Optional[Union[int, float]]=None
    country_code: Optional[str]=None
    total_score: int
    current_rank: str
    coins: int
    gems: int
    stars: int
    games_played: int
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_streak_days: int
    last_played_date: Optional[str]=None
    reminder_enabled: int
    reminder_time: Optional[str]=None
    is_premium: int
    adaptive_difficulty_factor: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Themes(BaseModel):
    key: str
    label: str
    is_premium: int
    unlock_cost_coins: int
    unlock_cost_gems: int
    primary_color_hex: str
    accent_color_hex: str
    created_at_dt: Optional[Any]=None


class ReadThemes(BaseModel):
    key: str
    label: str
    is_premium: int
    unlock_cost_coins: int
    unlock_cost_gems: int
    primary_color_hex: str
    accent_color_hex: str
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




class PostLevels(BaseModel):
    level_number: Optional[Union[int, float]]=None
    mode_type: str = Field(..., max_length=30)
    difficulty_band: str = Field(..., max_length=20)
    grid_size: Union[int, float] = Field(...)
    dot_pairs_json: Optional[str]=None
    time_limit_ms: Union[int, float] = Field(...)
    base_score: Union[int, float] = Field(...)
    hints_allowed: Union[int, float] = Field(...)
    is_endless_seed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLevelsId(BaseModel):
    id: str = Field(..., max_length=100)
    level_number: Optional[Union[int, float]]=None
    mode_type: str = Field(..., max_length=30)
    difficulty_band: str = Field(..., max_length=20)
    grid_size: Union[int, float] = Field(...)
    dot_pairs_json: Optional[str]=None
    time_limit_ms: Union[int, float] = Field(...)
    base_score: Union[int, float] = Field(...)
    hints_allowed: Union[int, float] = Field(...)
    is_endless_seed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPowerUps(BaseModel):
    key: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    effect_duration_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPowerUpsId(BaseModel):
    id: str = Field(..., max_length=100)
    key: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    effect_duration_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationLogs(BaseModel):
    profile_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    scheduled_for_dt: Optional[str]=None
    delivered_at_dt: Optional[str]=None
    opened: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    scheduled_for_dt: Optional[str]=None
    delivered_at_dt: Optional[str]=None
    opened: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAchievementDefinitions(BaseModel):
    category: str = Field(..., max_length=20)
    title: str = Field(..., max_length=100)
    description: str = Field(..., max_length=100)
    icon_asset: Optional[str]=None
    unlock_condition_json: Optional[str]=None
    reward_coins: Union[int, float] = Field(...)
    reward_gems: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementDefinitionsId(BaseModel):
    id: str = Field(..., max_length=100)
    category: str = Field(..., max_length=20)
    title: str = Field(..., max_length=100)
    description: str = Field(..., max_length=100)
    icon_asset: Optional[str]=None
    unlock_condition_json: Optional[str]=None
    reward_coins: Union[int, float] = Field(...)
    reward_gems: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerThemeUnlocks(BaseModel):
    profile_id: Union[int, float] = Field(...)
    theme_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_id: Optional[Union[int, float]]=None
    country_code: Optional[str]=None
    total_score: Union[int, float] = Field(...)
    current_rank: str = Field(..., max_length=30)
    coins: Union[int, float] = Field(...)
    gems: Union[int, float] = Field(...)
    stars: Union[int, float] = Field(...)
    games_played: Union[int, float] = Field(...)
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_streak_days: Union[int, float] = Field(...)
    last_played_date: Optional[str]=None
    reminder_enabled: Union[int, float] = Field(...)
    reminder_time: Optional[str]=None
    is_premium: Union[int, float] = Field(...)
    adaptive_difficulty_factor: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_id: Optional[Union[int, float]]=None
    country_code: Optional[str]=None
    total_score: Union[int, float] = Field(...)
    current_rank: str = Field(..., max_length=30)
    coins: Union[int, float] = Field(...)
    gems: Union[int, float] = Field(...)
    stars: Union[int, float] = Field(...)
    games_played: Union[int, float] = Field(...)
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_streak_days: Union[int, float] = Field(...)
    last_played_date: Optional[str]=None
    reminder_enabled: Union[int, float] = Field(...)
    reminder_time: Optional[str]=None
    is_premium: Union[int, float] = Field(...)
    adaptive_difficulty_factor: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIapProducts(BaseModel):
    product_key: str = Field(..., max_length=100)
    product_type: str = Field(..., max_length=30)
    label: str = Field(..., max_length=100)
    description: Optional[str]=None
    price_usd: Any = Field(...)
    reward_coins: Union[int, float] = Field(...)
    reward_gems: Union[int, float] = Field(...)
    reward_hints: Union[int, float] = Field(...)
    grants_premium: Union[int, float] = Field(...)
    grants_remove_ads: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIapProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_key: str = Field(..., max_length=100)
    product_type: str = Field(..., max_length=30)
    label: str = Field(..., max_length=100)
    description: Optional[str]=None
    price_usd: Any = Field(...)
    reward_coins: Union[int, float] = Field(...)
    reward_gems: Union[int, float] = Field(...)
    reward_hints: Union[int, float] = Field(...)
    grants_premium: Union[int, float] = Field(...)
    grants_remove_ads: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEndlessModeRuns(BaseModel):
    profile_id: Union[int, float] = Field(...)
    puzzles_solved: Union[int, float] = Field(...)
    total_score: Union[int, float] = Field(...)
    final_difficulty_factor: Any = Field(...)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEndlessModeRunsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    puzzles_solved: Union[int, float] = Field(...)
    total_score: Union[int, float] = Field(...)
    final_difficulty_factor: Any = Field(...)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerThemeUnlocksId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    theme_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardSnapshots(BaseModel):
    profile_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    country_code: Optional[str]=None
    total_score: Union[int, float] = Field(...)
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_rank: str = Field(..., max_length=30)
    global_rank_position: Optional[Union[int, float]]=None
    snapshot_period: str = Field(..., max_length=20)
    snapshotted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLevelRecords(BaseModel):
    profile_id: Union[int, float] = Field(...)
    level_id: Union[int, float] = Field(...)
    best_score: Union[int, float] = Field(...)
    best_time_ms: Optional[Union[int, float]]=None
    stars_earned: Union[int, float] = Field(...)
    mistakes_count: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerAvatars(BaseModel):
    asset_key: str = Field(..., max_length=255)
    label: str = Field(..., max_length=100)
    is_premium: Union[int, float] = Field(...)
    unlock_cost_coins: Union[int, float] = Field(...)
    unlock_cost_gems: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerAvatarsId(BaseModel):
    id: str = Field(..., max_length=100)
    asset_key: str = Field(..., max_length=255)
    label: str = Field(..., max_length=100)
    is_premium: Union[int, float] = Field(...)
    unlock_cost_coins: Union[int, float] = Field(...)
    unlock_cost_gems: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdEvents(BaseModel):
    profile_id: Union[int, float] = Field(...)
    ad_type: str = Field(..., max_length=30)
    reward_type: Optional[str]=None
    reward_amount: Union[int, float] = Field(...)
    level_id: Optional[Union[int, float]]=None
    completed: Union[int, float] = Field(...)
    shown_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    profile_id: Union[int, float] = Field(...)
    achievement_definition_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    achievement_definition_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    country_code: Optional[str]=None
    total_score: Union[int, float] = Field(...)
    fastest_solve_ms: Optional[Union[int, float]]=None
    current_rank: str = Field(..., max_length=30)
    global_rank_position: Optional[Union[int, float]]=None
    snapshot_period: str = Field(..., max_length=20)
    snapshotted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLevelRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    level_id: Union[int, float] = Field(...)
    best_score: Union[int, float] = Field(...)
    best_time_ms: Optional[Union[int, float]]=None
    stars_earned: Union[int, float] = Field(...)
    mistakes_count: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    ad_type: str = Field(..., max_length=30)
    reward_type: Optional[str]=None
    reward_amount: Union[int, float] = Field(...)
    level_id: Optional[Union[int, float]]=None
    completed: Union[int, float] = Field(...)
    shown_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerPurchases(BaseModel):
    profile_id: Union[int, float] = Field(...)
    iap_product_id: Union[int, float] = Field(...)
    transaction_id: str = Field(..., max_length=255)
    amount_usd: Any = Field(...)
    status: str = Field(..., max_length=20)
    purchased_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerPurchasesId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    iap_product_id: Union[int, float] = Field(...)
    transaction_id: str = Field(..., max_length=255)
    amount_usd: Any = Field(...)
    status: str = Field(..., max_length=20)
    purchased_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerAvatarUnlocks(BaseModel):
    profile_id: Union[int, float] = Field(...)
    avatar_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerAvatarUnlocksId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    avatar_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerDailyRewardClaims(BaseModel):
    profile_id: Union[int, float] = Field(...)
    daily_reward_id: Union[int, float] = Field(...)
    day_number: Union[int, float] = Field(...)
    claimed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerDailyRewardClaimsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    daily_reward_id: Union[int, float] = Field(...)
    day_number: Union[int, float] = Field(...)
    claimed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameSessions(BaseModel):
    profile_id: Union[int, float] = Field(...)
    level_id: Union[int, float] = Field(...)
    mode_type: str = Field(..., max_length=30)
    score: Union[int, float] = Field(...)
    base_score: Union[int, float] = Field(...)
    time_bonus: Union[int, float] = Field(...)
    accuracy_bonus: Union[int, float] = Field(...)
    combo_bonus: Union[int, float] = Field(...)
    time_taken_ms: Union[int, float] = Field(...)
    mistakes_count: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    combo_streak: Union[int, float] = Field(...)
    outcome: str = Field(..., max_length=20)
    coins_earned: Union[int, float] = Field(...)
    gems_earned: Union[int, float] = Field(...)
    stars_earned: Union[int, float] = Field(...)
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyRewards(BaseModel):
    day_number: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=30)
    reward_coins: Union[int, float] = Field(...)
    reward_gems: Union[int, float] = Field(...)
    reward_hints: Union[int, float] = Field(...)
    reward_label: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyRewardsId(BaseModel):
    id: str = Field(..., max_length=100)
    day_number: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=30)
    reward_coins: Union[int, float] = Field(...)
    reward_gems: Union[int, float] = Field(...)
    reward_hints: Union[int, float] = Field(...)
    reward_label: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    level_id: Union[int, float] = Field(...)
    mode_type: str = Field(..., max_length=30)
    score: Union[int, float] = Field(...)
    base_score: Union[int, float] = Field(...)
    time_bonus: Union[int, float] = Field(...)
    accuracy_bonus: Union[int, float] = Field(...)
    combo_bonus: Union[int, float] = Field(...)
    time_taken_ms: Union[int, float] = Field(...)
    mistakes_count: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    combo_streak: Union[int, float] = Field(...)
    outcome: str = Field(..., max_length=20)
    coins_earned: Union[int, float] = Field(...)
    gems_earned: Union[int, float] = Field(...)
    stars_earned: Union[int, float] = Field(...)
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostThemes(BaseModel):
    key: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    is_premium: Union[int, float] = Field(...)
    unlock_cost_coins: Union[int, float] = Field(...)
    unlock_cost_gems: Union[int, float] = Field(...)
    primary_color_hex: str = Field(..., max_length=10)
    accent_color_hex: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutThemesId(BaseModel):
    id: str = Field(..., max_length=100)
    key: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    is_premium: Union[int, float] = Field(...)
    unlock_cost_coins: Union[int, float] = Field(...)
    unlock_cost_gems: Union[int, float] = Field(...)
    primary_color_hex: str = Field(..., max_length=10)
    accent_color_hex: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerPowerUpInventory(BaseModel):
    profile_id: Union[int, float] = Field(...)
    power_up_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerPowerUpInventoryId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    power_up_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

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



# Query Parameter Validation Schemas

class GetPowerUpsIdQueryParams(BaseModel):
    """Query parameter validation for get_power_ups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLevelsIdQueryParams(BaseModel):
    """Query parameter validation for get_levels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLevelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_levels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePowerUpsIdQueryParams(BaseModel):
    """Query parameter validation for delete_power_ups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementDefinitionsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievement_definitions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementDefinitionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievement_definitions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerThemeUnlocksIdQueryParams(BaseModel):
    """Query parameter validation for get_player_theme_unlocks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerAvatarsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_avatars_id"""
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


class GetIapProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_iap_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIapProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_iap_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEndlessModeRunsIdQueryParams(BaseModel):
    """Query parameter validation for get_endless_mode_runs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEndlessModeRunsIdQueryParams(BaseModel):
    """Query parameter validation for delete_endless_mode_runs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerThemeUnlocksIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_theme_unlocks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLevelRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_level_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_ad_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLevelRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_level_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerAvatarsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_avatars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerPurchasesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ad_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerPurchasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerAvatarUnlocksIdQueryParams(BaseModel):
    """Query parameter validation for get_player_avatar_unlocks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerAvatarUnlocksIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_avatar_unlocks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerDailyRewardClaimsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_daily_reward_claims_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerDailyRewardClaimsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_daily_reward_claims_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetThemesIdQueryParams(BaseModel):
    """Query parameter validation for get_themes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyRewardsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_rewards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyRewardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_rewards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteThemesIdQueryParams(BaseModel):
    """Query parameter validation for delete_themes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerPowerUpInventoryIdQueryParams(BaseModel):
    """Query parameter validation for get_player_power_up_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerPowerUpInventoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_power_up_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
