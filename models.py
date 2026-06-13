from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AchievementDefinitions(Base):
    __tablename__ = "achievement_definitions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String)
    title = Column(String)
    description = Column(String)
    icon_asset = Column(String, nullable=True)
    unlock_condition_json = Column(String, nullable=True)
    reward_coins = Column(Integer)
    reward_gems = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Achievements(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    achievement_definition_id = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AdEvents(Base):
    __tablename__ = "ad_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    ad_type = Column(String)
    reward_type = Column(String, nullable=True)
    reward_amount = Column(Integer)
    level_id = Column(Integer, nullable=True)
    completed = Column(Integer)
    shown_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyRewards(Base):
    __tablename__ = "daily_rewards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    day_number = Column(Integer)
    reward_type = Column(String)
    reward_coins = Column(Integer)
    reward_gems = Column(Integer)
    reward_hints = Column(Integer)
    reward_label = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EndlessModeRuns(Base):
    __tablename__ = "endless_mode_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    puzzles_solved = Column(Integer)
    total_score = Column(Integer)
    final_difficulty_factor = Column(Float)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameSessions(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    level_id = Column(Integer)
    mode_type = Column(String)
    score = Column(Integer)
    base_score = Column(Integer)
    time_bonus = Column(Integer)
    accuracy_bonus = Column(Integer)
    combo_bonus = Column(Integer)
    time_taken_ms = Column(Integer)
    mistakes_count = Column(Integer)
    hints_used = Column(Integer)
    combo_streak = Column(Integer)
    outcome = Column(String)
    coins_earned = Column(Integer)
    gems_earned = Column(Integer)
    stars_earned = Column(Integer)
    played_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IapProducts(Base):
    __tablename__ = "iap_products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_key = Column(String)
    product_type = Column(String)
    label = Column(String)
    description = Column(String, nullable=True)
    price_usd = Column(Float)
    reward_coins = Column(Integer)
    reward_gems = Column(Integer)
    reward_hints = Column(Integer)
    grants_premium = Column(Integer)
    grants_remove_ads = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaderboardSnapshots(Base):
    __tablename__ = "leaderboard_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    display_name = Column(String)
    country_code = Column(String, nullable=True)
    total_score = Column(Integer)
    fastest_solve_ms = Column(Integer, nullable=True)
    current_rank = Column(String)
    global_rank_position = Column(Integer, nullable=True)
    snapshot_period = Column(String)
    snapshotted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LevelRecords(Base):
    __tablename__ = "level_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    level_id = Column(Integer)
    best_score = Column(Integer)
    best_time_ms = Column(Integer, nullable=True)
    stars_earned = Column(Integer)
    mistakes_count = Column(Integer)
    hints_used = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Levels(Base):
    __tablename__ = "levels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level_number = Column(Integer, nullable=True)
    mode_type = Column(String)
    difficulty_band = Column(String)
    grid_size = Column(Integer)
    dot_pairs_json = Column(String, nullable=True)
    time_limit_ms = Column(Integer)
    base_score = Column(Integer)
    hints_allowed = Column(Integer)
    is_endless_seed = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationLogs(Base):
    __tablename__ = "notification_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String)
    scheduled_for_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    delivered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    opened = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerAvatarUnlocks(Base):
    __tablename__ = "player_avatar_unlocks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    avatar_id = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerAvatars(Base):
    __tablename__ = "player_avatars"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_key = Column(String)
    label = Column(String)
    is_premium = Column(Integer)
    unlock_cost_coins = Column(Integer)
    unlock_cost_gems = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerDailyRewardClaims(Base):
    __tablename__ = "player_daily_reward_claims"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    daily_reward_id = Column(Integer)
    day_number = Column(Integer)
    claimed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerPowerUpInventory(Base):
    __tablename__ = "player_power_up_inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    power_up_id = Column(Integer)
    quantity = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerPurchases(Base):
    __tablename__ = "player_purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    iap_product_id = Column(Integer)
    transaction_id = Column(String)
    amount_usd = Column(Float)
    status = Column(String)
    purchased_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerThemeUnlocks(Base):
    __tablename__ = "player_theme_unlocks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    theme_id = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PowerUps(Base):
    __tablename__ = "power_ups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String)
    label = Column(String)
    description = Column(String, nullable=True)
    cost_coins = Column(Integer)
    cost_gems = Column(Integer)
    effect_duration_ms = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    avatar_id = Column(Integer, nullable=True)
    country_code = Column(String, nullable=True)
    total_score = Column(Integer)
    current_rank = Column(String)
    coins = Column(Integer)
    gems = Column(Integer)
    stars = Column(Integer)
    games_played = Column(Integer)
    fastest_solve_ms = Column(Integer, nullable=True)
    current_streak_days = Column(Integer)
    last_played_date = Column(String, nullable=True)
    reminder_enabled = Column(Integer)
    reminder_time = Column(String, nullable=True)
    is_premium = Column(Integer)
    adaptive_difficulty_factor = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Themes(Base):
    __tablename__ = "themes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String)
    label = Column(String)
    is_premium = Column(Integer)
    unlock_cost_coins = Column(Integer)
    unlock_cost_gems = Column(Integer)
    primary_color_hex = Column(String)
    accent_color_hex = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


