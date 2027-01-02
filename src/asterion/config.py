from functools import lru_cache
from typing import Literal, Self

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ASTERION_",
        env_file=".env",
        env_file_encoding="utf-8",
        # Uma variável vazia (ex.: ASTERION_COMMUNITY_CHAT_ID=) vale o padrão do código,
        # como se a linha não existisse. Assim o .env.example pode ser copiado sem quebrar.
        env_ignore_empty=True,
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    database_url: str = "postgresql+asyncpg://asterion:asterion@localhost:5432/asterion"
    redis_url: str = "redis://localhost:6379/0"

    server_id: str = Field(default="asterion", min_length=1, max_length=64)
    blocked_character_names: frozenset[str] = frozenset()
    # Official Telegram file_ids or file: paths, keyed by screen ID. No bundled artwork.
    creation_images: dict[str, str] = {}

    telegram_bot_enabled: bool = False
    # Contratos Regionais: off until the author resolves docs/CONTRATOS_REGIONAIS_CONFLITOS.md.
    contracts_enabled: bool = False
    # Tipos novos de Contrato (Mista, Busca, Elite, Narrativo): desligados até o Pedro ligar.
    contract_types_enabled: bool = False
    # História em 6 atos: desligada até o Pedro mandar ligar.
    story_enabled: bool = False
    # Missões Secundárias: desligadas até o Pedro mandar ligar.
    side_missions_enabled: bool = False
    # Telemetria de TTK do Beta (docs/TTK_DESENHO.md): desligada até ser habilitada. Só grava
    # uma linha por combate de Caçada Manual/Ronda; nunca muda regra de jogo.
    ttk_telemetry: bool = False
    # Identificador imutável do deploy (ex.: git rev-parse --short HEAD), definido no .env de
    # produção. Sem ele a telemetria grava "unknown".
    build_version: str = Field(default="unknown", min_length=1, max_length=64)
    telegram_bot_token: str | None = None
    telegram_mode: Literal["polling", "webhook"] = "polling"
    telegram_webhook_secret: str | None = None
    # Technical flood guard per player (not a game rule): burst size and refill per second.
    rate_limit_burst: int = Field(default=12, ge=1)
    rate_limit_per_second: float = Field(default=4.0, gt=0)
    # Community supergroup and its Mercado topic; unset means Divulgar shows copy text.
    community_chat_id: int | None = None
    community_market_topic_id: int | None = None
    # Topic of the same supergroup for group requests; unset hides Procurar Grupo.
    community_group_topic_id: int | None = None
    # Relatos topic of the same supergroup; unset means Compartilhar História is off.
    community_relatos_topic_id: int | None = None
    # Tópico Chat Global do mesmo grupo, para o Divulgar História; vazio = texto para copiar.
    community_global_topic_id: int | None = None
    # Tópico Histórias do mesmo grupo, para o Divulgar História; vazio = usa o Chat Global.
    community_stories_topic_id: int | None = None
    # Teste (beta): nomes de personagem que mandam História sem o limite diário. Vazio = desligado.
    history_share_test_names: str = ""
    # Tópico do mesmo supergrupo para os avisos de O Despertar dos Flagelos (nascimento e
    # morte); sem ele vale o tópico oficial (``flagelo_handlers.notice_target``).
    community_events_topic_id: int | None = None
    # O mesmo para A Ruptura do Véu; sem ele vale o tópico oficial
    # (``world_event_veu_handlers.veu_notice_target``).
    community_veu_topic_id: int | None = None
    community_chronicle_topic_id: int | None = None
    # O mesmo para o Juramento da Guilda (``oath_handlers.oath_notice_target``).
    community_oath_topic_id: int | None = None
    # O mesmo para a Expedição (``expedition_handlers.expedition_notice_target``).
    community_expedition_topic_id: int | None = None
    # Batalha de Guildas: o autor ainda não escolheu o tópico; sem ele nenhum aviso sai.
    community_guild_battle_topic_id: int | None = None
    # Aviso de Feito concluído; sem ele vale o tópico 441 (``achievement_notice``).
    community_achievements_topic_id: int | None = None
    # §32.3 public invite link of the Comunidade Oficial; o padrão é o link do autor.
    community_url: str | None = "https://t.me/+KyZfdLBys4A0YjYx"
    # Comunidade (auditoria visual, Fase C3 §R): o Instagram padrão é o link do autor.
    community_instagram_url: str | None = "https://www.instagram.com/asterionmmo"
    community_twitter_url: str | None = None
    community_reddit_url: str | None = None
    # Operation metrics and alerts (B6). Not game rules: technical thresholds.
    # Port of the /metrics server inside the polling bot; unset means no server.
    metrics_port: int | None = Field(default=None, ge=1, le=65535)
    # When set, /metrics requires "Authorization: Bearer <token>".
    metrics_token: str | None = None
    # Telegram chat that receives operator alerts; unset means alerts are off.
    alert_chat_id: int | None = None
    alert_job_failures: int = Field(default=3, ge=1)
    alert_outbox_backlog: int = Field(default=500, ge=1)
    alert_outbox_age_seconds: int = Field(default=1800, ge=60)
    alert_cooldown_seconds: int = Field(default=1800, ge=60)

    @field_validator(
        "community_chat_id",
        "community_market_topic_id",
        "community_relatos_topic_id",
        "community_group_topic_id",
        "community_global_topic_id",
        "community_stories_topic_id",
        "community_events_topic_id",
        "community_veu_topic_id",
        "community_chronicle_topic_id",
        "community_oath_topic_id",
        "community_expedition_topic_id",
        "community_guild_battle_topic_id",
        "community_achievements_topic_id",
        "community_instagram_url",
        "community_twitter_url",
        "community_reddit_url",
        "metrics_port",
        "alert_chat_id",
        "patron_price_cents",
        "chronicle_pass_price_cents",
        mode="before",
    )
    @classmethod
    def blank_is_none(cls, value: object) -> object:
        # .env.example leaves these blank ("VAR="); blank means unset, not an error.
        if isinstance(value, str) and not value.strip():
            return None
        return value

    # GDD §35 paid products through the InfinitePay checkout. Prices are commercial
    # configuration in centavos; a product without a price is not for sale.
    infinitepay_handle: str | None = None
    # Secret: only in the environment, never in the code or in commits.
    infinitepay_api_key: str | None = None
    infinitepay_api_url: str = "https://api.checkout.infinitepay.io"
    # Public HTTPS address of the API, e.g. https://pagamentos.exemplo.com.br
    payments_public_url: str | None = None
    # Secret path token: the webhook URL carries it, forged notices without it fail.
    payments_webhook_token: str | None = Field(default=None, min_length=24)
    patron_price_cents: int | None = Field(default=None, ge=100)
    chronicle_pass_price_cents: int | None = Field(default=None, ge=100)
    payment_link_minutes: int = Field(default=60, ge=5, le=1440)

    @property
    def payments_enabled(self) -> bool:
        return bool(
            self.infinitepay_handle and self.payments_public_url and self.payments_webhook_token
        )

    def product_price_cents(self, product_id: str) -> int | None:
        return {
            "patron": self.patron_price_cents,
            "chronicle_pass": self.chronicle_pass_price_cents,
        }.get(product_id)

    @model_validator(mode="after")
    def validate_payments(self) -> Self:
        if self.payments_public_url and not self.payments_public_url.startswith("https://"):
            raise ValueError("PAYMENTS_PUBLIC_URL must use https://")
        return self

    @model_validator(mode="after")
    def validate_telegram(self) -> Self:
        if self.telegram_bot_enabled and not self.telegram_bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required when the Telegram bot is enabled")
        if (
            self.telegram_bot_enabled
            and self.telegram_mode == "webhook"
            and not self.telegram_webhook_secret
        ):
            raise ValueError("TELEGRAM_WEBHOOK_SECRET is required in webhook mode")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
