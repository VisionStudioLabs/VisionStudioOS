#!/usr/bin/env python3
"""
Code Database Generator
Generates actual database schema files with template support
"""

import sys
from pathlib import Path

class DatabaseCodeGenerator:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.templates_dir = Path(__file__).parent.parent / "templates"
        
    def generate(self):
        """Generate database schema"""
        database_dir = self.feature_dir / "code" / "database"
        database_dir.mkdir(parents=True, exist_ok=True)

        # P3: 오염 파일 정리 — 생성 전 기존 파일 전체 삭제 (schema.js + schema.sql 공존 방지)
        for f in database_dir.iterdir():
            if f.is_file():
                f.unlink()

        prd_content = ""
        if self.prd_file.exists():
            prd_content = self.prd_file.read_text(encoding='utf-8')

        context_file = self.feature_dir / "context.analysis.json"
        context = {"domain": "generic"}
        if context_file.exists():
            import json
            context = json.loads(context_file.read_text(encoding='utf-8', errors='replace'))

        domain = context.get("domain", "generic")
        db_type = self._select_database(domain, prd_content)
        feature_name = self.feature_dir.name
        # P4: 도메인 매핑 검증 로그
        print(f"  [DB] domain={domain} → db_type={db_type}")

        if domain in ("video_streaming", "streaming", "video"):
            self._generate_video_streaming_schema(database_dir)
        elif domain == "gaming":
            self._generate_gaming_schema(database_dir)
        elif domain == 'smart_city':
            self._generate_smart_city_schema(database_dir)
        elif db_type == "influxdb":
            self._generate_influxdb(database_dir, feature_name)
        elif db_type == "timescaledb":
            self._generate_timescaledb(database_dir, feature_name)
        elif db_type == "mongodb":
            self._generate_mongodb(database_dir, feature_name)
        else:
            self._generate_postgresql(database_dir, feature_name)

        return {
            "status": "SUCCESS",
            "database": db_type,
            "files_generated": 1,
            "output_dir": str(database_dir)
        }
    
    def _select_database(self, domain: str, content: str) -> str:
        """Gap V: domain 기반 DB 선택 (video_streaming→PostgreSQL, iot→InfluxDB, fintech→TimescaleDB)"""
        domain_db_map = {
            'iot': 'influxdb',
            'fintech': 'timescaledb',
            'video_streaming': 'postgresql',
            'ecommerce': 'postgresql',
            'gaming': 'postgresql',
            'social_media': 'postgresql',
            'supply_chain': 'postgresql',
            'payment': 'postgresql',
            'smart_city': 'postgresql',
            'generic': 'postgresql',
        }
        if domain in domain_db_map:
            return domain_db_map[domain]
        # PRD 키워드 fallback
        content_lower = content.lower()
        if 'mongodb' in content_lower or 'mongo' in content_lower:
            return 'mongodb'
        if 'influx' in content_lower or 'time series' in content_lower:
            return 'influxdb'
        if 'timescale' in content_lower:
            return 'timescaledb'
        return 'postgresql'

    def _detect_database(self, content):
        """Legacy fallback"""
        content_lower = content.lower()
        if "mongodb" in content_lower or "mongo" in content_lower:
            return "mongodb"
        return "postgresql"

    def _generate_influxdb(self, database_dir, feature_name):
        """Generate InfluxDB schema for IoT domain"""
        schema = f'''# InfluxDB Schema - {feature_name}
# Measurements (tables)

# device_metrics measurement
# Tags: device_id, device_type, location
# Fields: temperature, humidity, pressure, battery_level
# Time: timestamp (nanoseconds)

# device_events measurement
# Tags: device_id, event_type, severity
# Fields: message, value
# Time: timestamp

# Retention Policies
# raw_data: 7 days (high resolution)
# downsampled_1h: 90 days (1-hour averages)
# downsampled_1d: 2 years (daily averages)
'''
        (database_dir / 'schema.flux').write_text(schema, encoding='utf-8')
        init_script = f'''import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS

def create_buckets(client, org):
    buckets_api = client.buckets_api()
    for bucket_name, retention_days in [
        ("{feature_name}_raw", 7),
        ("{feature_name}_1h", 90),
        ("{feature_name}_1d", 730),
    ]:
        retention = influxdb_client.BucketRetentionRules(
            type="expire", every_seconds=retention_days * 86400
        )
        buckets_api.create_bucket(
            bucket_name=bucket_name,
            retention_rules=retention,
            org=org
        )
'''
        (database_dir / 'init_db.py').write_text(init_script, encoding='utf-8')

    def _generate_timescaledb(self, database_dir, feature_name):
        """Generate TimescaleDB schema for Fintech domain"""
        schema = f'''-- TimescaleDB Schema - {feature_name}

CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS market_data (
    time        TIMESTAMPTZ NOT NULL,
    symbol      VARCHAR(20) NOT NULL,
    open        NUMERIC(18,8),
    high        NUMERIC(18,8),
    low         NUMERIC(18,8),
    close       NUMERIC(18,8),
    volume      BIGINT,
    source      VARCHAR(50)
);

SELECT create_hypertable(\'market_data\', \'time\', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS transactions (
    time        TIMESTAMPTZ NOT NULL,
    tx_id       UUID DEFAULT gen_random_uuid(),
    account_id  UUID NOT NULL,
    amount      NUMERIC(18,2) NOT NULL,
    currency    VARCHAR(10) DEFAULT \'USD\',
    tx_type     VARCHAR(20),
    status      VARCHAR(20) DEFAULT \'pending\'
);

SELECT create_hypertable(\'transactions\', \'time\', if_not_exists => TRUE);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_market_data_symbol ON market_data(symbol, time DESC);
CREATE INDEX IF NOT EXISTS idx_transactions_account ON transactions(account_id, time DESC);

-- Continuous aggregates
CREATE MATERIALIZED VIEW IF NOT EXISTS market_data_1h
WITH (timescaledb.continuous) AS
SELECT time_bucket(\'1 hour\', time) AS bucket,
       symbol,
       first(open, time) AS open,
       max(high) AS high,
       min(low) AS low,
       last(close, time) AS close,
       sum(volume) AS volume
FROM market_data
GROUP BY bucket, symbol;
'''
        (database_dir / 'schema.sql').write_text(schema, encoding='utf-8')
    
    def _generate_smart_city_schema(self, database_dir):
        """Smart City Management Platform PostgreSQL schema"""
        schema = '''-- Smart City Management Platform Schema

CREATE TABLE IF NOT EXISTS citizens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    zone_id VARCHAR(50) DEFAULT \'ZONE-001\',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS traffic_zones (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    signal_timing INTEGER DEFAULT 30,
    congestion_score INTEGER DEFAULT 0,
    vehicle_count INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS traffic_incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    zone_id VARCHAR(50) REFERENCES traffic_zones(id) ON DELETE SET NULL,
    type VARCHAR(50) NOT NULL,
    severity INTEGER DEFAULT 1,
    location_lat FLOAT,
    location_lng FLOAT,
    status VARCHAR(20) DEFAULT \'reported\',
    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS energy_meters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    zone_id VARCHAR(50) REFERENCES traffic_zones(id) ON DELETE SET NULL,
    meter_type VARCHAR(50),
    demand_kw FLOAT DEFAULT 0,
    renewable_pct FLOAT DEFAULT 0,
    status VARCHAR(20) DEFAULT \'active\',
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS safety_incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type VARCHAR(50) NOT NULL,
    severity INTEGER DEFAULT 1,
    location_lat FLOAT,
    location_lng FLOAT,
    status VARCHAR(20) DEFAULT \'reported\',
    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS emergency_units (
    id VARCHAR(50) PRIMARY KEY,
    type VARCHAR(30) NOT NULL,
    status VARCHAR(20) DEFAULT \'available\',
    location_lat FLOAT,
    location_lng FLOAT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS service_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tracking_id VARCHAR(20) UNIQUE NOT NULL,
    citizen_id UUID REFERENCES citizens(id) ON DELETE SET NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    location VARCHAR(255),
    status VARCHAR(20) DEFAULT \'submitted\',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS env_readings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sensor_id VARCHAR(50) NOT NULL,
    pm25 FLOAT DEFAULT 0,
    co2 FLOAT DEFAULT 0,
    no2 FLOAT DEFAULT 0,
    noise_db FLOAT DEFAULT 0,
    water_quality FLOAT DEFAULT 100,
    ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS iot_sensors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type VARCHAR(50) NOT NULL,
    location_lat FLOAT,
    location_lng FLOAT,
    zone_id VARCHAR(50) REFERENCES traffic_zones(id) ON DELETE SET NULL,
    status VARCHAR(20) DEFAULT \'active\',
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS carbon_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source VARCHAR(100),
    kg_co2 FLOAT DEFAULT 0,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes on FK columns
CREATE INDEX IF NOT EXISTS idx_traffic_incidents_zone ON traffic_incidents(zone_id);
CREATE INDEX IF NOT EXISTS idx_traffic_incidents_status ON traffic_incidents(status);
CREATE INDEX IF NOT EXISTS idx_energy_meters_zone ON energy_meters(zone_id);
CREATE INDEX IF NOT EXISTS idx_safety_incidents_status ON safety_incidents(status);
CREATE INDEX IF NOT EXISTS idx_service_requests_citizen ON service_requests(citizen_id);
CREATE INDEX IF NOT EXISTS idx_service_requests_status ON service_requests(status);
CREATE INDEX IF NOT EXISTS idx_env_readings_sensor ON env_readings(sensor_id, ts DESC);
CREATE INDEX IF NOT EXISTS idx_iot_sensors_zone ON iot_sensors(zone_id);
CREATE INDEX IF NOT EXISTS idx_iot_sensors_type ON iot_sensors(type);
'''
        (database_dir / 'schema.sql').write_text(schema, encoding='utf-8')

    def _generate_gaming_schema(self, database_dir):
        """Generate Gaming/Metaverse PostgreSQL schema with FK indexes"""
        schema = '''-- Gaming & Metaverse Platform Schema

CREATE TABLE IF NOT EXISTS players (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    level INTEGER DEFAULT 1,
    experience_points INTEGER DEFAULT 0,
    virtual_currency INTEGER DEFAULT 1000,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS game_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    host_player_id UUID REFERENCES players(id) ON DELETE SET NULL,
    game_type VARCHAR(50) NOT NULL,
    map_id VARCHAR(100),
    max_players INTEGER DEFAULT 10,
    current_players INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT \'waiting\',
    started_at TIMESTAMP,
    ended_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS session_players (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES game_sessions(id) ON DELETE CASCADE,
    player_id UUID REFERENCES players(id) ON DELETE CASCADE,
    score INTEGER DEFAULT 0,
    kills INTEGER DEFAULT 0,
    deaths INTEGER DEFAULT 0,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS leaderboards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    player_id UUID REFERENCES players(id) ON DELETE CASCADE,
    game_type VARCHAR(50) NOT NULL,
    score INTEGER DEFAULT 0,
    rank INTEGER,
    season VARCHAR(20) DEFAULT \'season_1\',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS nft_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID REFERENCES players(id) ON DELETE SET NULL,
    token_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    item_type VARCHAR(50),
    rarity VARCHAR(20) DEFAULT \'common\',
    price NUMERIC(18,2),
    is_listed BOOLEAN DEFAULT FALSE,
    metadata_uri VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS avatars (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    player_id UUID REFERENCES players(id) ON DELETE CASCADE,
    name VARCHAR(100),
    appearance JSONB DEFAULT \'{}\',
    equipped_items JSONB DEFAULT \'[]\',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS worlds (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    creator_id UUID REFERENCES players(id) ON DELETE SET NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    world_type VARCHAR(50),
    max_capacity INTEGER DEFAULT 100,
    is_public BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS guilds (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    leader_id UUID REFERENCES players(id) ON DELETE SET NULL,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    max_members INTEGER DEFAULT 50,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    player_id UUID REFERENCES players(id) ON DELETE CASCADE,
    achievement_type VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes on FK columns
CREATE INDEX IF NOT EXISTS idx_game_sessions_host ON game_sessions(host_player_id);
CREATE INDEX IF NOT EXISTS idx_session_players_session ON session_players(session_id);
CREATE INDEX IF NOT EXISTS idx_session_players_player ON session_players(player_id);
CREATE INDEX IF NOT EXISTS idx_leaderboards_player ON leaderboards(player_id);
CREATE INDEX IF NOT EXISTS idx_leaderboards_game_type ON leaderboards(game_type, score DESC);
CREATE INDEX IF NOT EXISTS idx_nft_items_owner ON nft_items(owner_id);
CREATE INDEX IF NOT EXISTS idx_nft_items_listed ON nft_items(is_listed);
CREATE INDEX IF NOT EXISTS idx_avatars_player ON avatars(player_id);
CREATE INDEX IF NOT EXISTS idx_worlds_creator ON worlds(creator_id);
CREATE INDEX IF NOT EXISTS idx_guilds_leader ON guilds(leader_id);
CREATE INDEX IF NOT EXISTS idx_achievements_player ON achievements(player_id);
'''
        (database_dir / 'schema.sql').write_text(schema, encoding='utf-8')

    def _generate_video_streaming_schema(self, database_dir):
        """Generate Video Streaming PostgreSQL schema"""
        schema = '''-- Video Streaming Platform Schema

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS videos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT \'processing\',  -- processing, ready, failed
    duration_seconds INTEGER,
    file_size_bytes BIGINT,
    storage_path VARCHAR(500),
    hls_url VARCHAR(500),
    thumbnail_url VARCHAR(500),
    views BIGINT DEFAULT 0,
    is_public BOOLEAN DEFAULT TRUE,
    tags TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS video_formats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    resolution VARCHAR(10),  -- 360p, 720p, 1080p
    bitrate INTEGER,
    file_path VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS live_streams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    stream_key VARCHAR(64) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT \'idle\',  -- idle, live, ended
    rtmp_url VARCHAR(500),
    hls_url VARCHAR(500),
    viewer_count INTEGER DEFAULT 0,
    started_at TIMESTAMP,
    ended_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS view_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    watched_seconds INTEGER DEFAULT 0,
    completed BOOLEAN DEFAULT FALSE,
    viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recommendations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    score FLOAT NOT NULL,
    reason VARCHAR(50),  -- collaborative, content_based, trending
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_videos_user_id ON videos(user_id);
CREATE INDEX idx_videos_status ON videos(status);
CREATE INDEX idx_videos_created_at ON videos(created_at DESC);
CREATE INDEX idx_view_history_user_id ON view_history(user_id);
CREATE INDEX idx_view_history_video_id ON view_history(video_id);
CREATE INDEX idx_recommendations_user_id ON recommendations(user_id);
CREATE INDEX idx_live_streams_status ON live_streams(status);
'''
        (database_dir / "schema.sql").write_text(schema, encoding='utf-8')

    def _generate_postgresql(self, database_dir, feature_name):
        """Generate PostgreSQL schema from template"""
        template = (self.templates_dir / "postgresql.schema.sql.j2").read_text(encoding='utf-8', errors='replace')
        schema_sql = template.replace("{{ feature_name }}", feature_name)
        (database_dir / "schema.sql").write_text(schema_sql, encoding='utf-8')
    
    def _generate_mongodb(self, database_dir, feature_name):
        """Generate MongoDB schema from template"""
        template = (self.templates_dir / "mongodb.schema.js.j2").read_text(encoding='utf-8', errors='replace')
        schema_js = template.replace("{{ feature_name }}", feature_name)
        (database_dir / "schema.js").write_text(schema_js, encoding='utf-8')

def main():
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    generator = DatabaseCodeGenerator(feature_dir)
    result = generator.generate()
    
    print(f"Database Code Generation Complete")
    print(f"Status: {result['status']}")
    print(f"Database: {result['database']}")
    print(f"Files Generated: {result['files_generated']}")
    
    return 0 if result['status'] == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())
