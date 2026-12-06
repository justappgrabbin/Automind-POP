# Overview

The Consciousness Platform is a sophisticated spiritual development application that integrates Human Design chart calculations with a multi-layered consciousness tracking system. The platform provides users with personalized astrological insights, shadow work guidance, and AI-powered consciousness body agents that help navigate spiritual growth and self-awareness.

The system combines authentic astronomical calculations (using Swiss Ephemeris), Human Design bodygraph generation, real-time field awareness tracking, and GPT-powered AI agents representing nine distinct consciousness bodies. Users can track their spiritual evolution, receive daily cosmic energy readings, engage with AI consciousness guides, and explore their unique energetic blueprint through multiple analytical lenses.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

**Technology Stack**: Streamlit web framework with custom CSS for mystical/spiritual theming

**Core UI Patterns**:
- Login/registration flow with cosmic energy display
- Tab-based navigation for main application sections
- Real-time field awareness widgets in sidebar
- Interactive consciousness tracking charts using Plotly
- Streaming sentence generation for shadow work insights

**State Management**: Streamlit session state for authentication, user data caching, and UI persistence

**Design Philosophy**: Mystical, consciousness-focused aesthetic with purple/gold color schemes, serif fonts (Cormorant Garamond), and spiritual terminology throughout the interface

## Backend Architecture

**Data Storage Strategy**: 
- **Primary**: PostgreSQL database via SQLAlchemy ORM (when available)
- **Fallback**: JSON file storage in `data/` directory
- Dual-mode architecture allows operation with or without database connection

**Authentication System**:
- SHA-256 password hashing
- Session-based authentication via Streamlit session state
- User registration with birth chart information collection
- AuthManager handles user creation and validation

**Human Design Calculation Engine**:
- Multiple calculator implementations (HDKit, AuthenticHDCalculator, GeneticMatrixCalculator)
- Swiss Ephemeris integration for professional-grade astronomical precision
- Calculates complete bodygraph with gates, lines, colors, tones, and bases
- Supports residence squares, variables, orientation, and incarnation cross
- Chart storage in JSON format per user

**Consciousness Tracking System**:
- Multi-dimensional metrics: resonance, integration, distortion, inversion
- Time-series data storage for historical analysis
- Field dominance tracking (Mind/Heart/Body)
- Node alignment analysis (True Node vs Mean Node)
- Embodiment engine analyzes text input to determine field activation

**AI Agent Architecture**:
- Nine consciousness body agents (Physical, Emotional, Mind, Identity, Field, Higher Self, Shadow, Witness, Synth)
- Each agent has unique personality, focus areas, and chart-based context
- OpenAI GPT-4o integration for natural language conversations
- Context-aware responses using user's Human Design chart data
- Glyph-based inter-body communication system

**Sentence Generation System**:
- Shadow work sentence templates tied to gate themes
- Field-specific sentence variations (Mind/Heart/Body)
- Streaming sentence delivery for contemplative practice
- Integration with user's active gates and current field state

## Data Models

**User Model** (SQLAlchemy):
- Core identity (username, password_hash, registration_date)
- Birth information (date, time, city, country)
- Profile data (display_name, bio, preferences as JSON)
- Relationships to consciousness entries, shadow insights, body interactions, file uploads, etc.

**Chart Storage**:
- JSON-based per-user chart files in `user_charts/` directory
- Contains complete Human Design calculation results
- Includes metadata (generation timestamp, birth info, username)

**Consciousness Data**:
- Time-stamped entries with multiple consciousness metrics
- Field dominance percentages
- Node alignment trends
- Historical tracking for visualization

## Key Architectural Decisions

**Dual Storage Strategy**:
- **Problem**: Need to support both local development and production deployment
- **Solution**: Database-first with JSON fallback ensures app works in all environments
- **Trade-off**: Requires maintaining two data access paths, but provides flexibility and resilience

**Multiple HD Calculators**:
- **Problem**: Different users may want different calculation methodologies (Genetic Matrix vs traditional)
- **Solution**: Implemented multiple calculator classes with standardized output formats
- **Rationale**: Allows for professional-grade accuracy while supporting different HD calculation schools

**Nine Body Agent System**:
- **Problem**: Users need multi-perspective guidance for holistic consciousness development
- **Solution**: Separate AI agents each representing a consciousness body with unique personality and focus
- **Design**: Each agent accesses the same chart data but interprets through its specific lens
- **Benefit**: Provides diverse perspectives while maintaining coherence through shared chart foundation

**Field Awareness Engine**:
- **Problem**: Users need real-time feedback on which field (Mind/Heart/Body) is dominant
- **Solution**: Keyword analysis and pattern matching in user text input
- **Implementation**: Weight-based scoring system assigns field dominance percentages
- **Use Case**: Enables field-specific guidance and helps users understand their energetic state

**Glyph Communication System**:
- **Problem**: Need symbolic shorthand for inter-body consciousness communication
- **Solution**: Elemental glyphs (Fire, Water, Air, Earth, etc.) and DNA codon glyphs
- **Purpose**: Allows bodies to reference complex concepts efficiently in AI prompts
- **Expansion**: Body-specific vocabularies for specialized communication

# External Dependencies

## Third-Party APIs

**OpenAI GPT-4o**:
- Powers all nine consciousness body AI agents
- Generates shadow work insights and personalized guidance
- Requires `OPENAI_API_KEY` environment variable
- Used throughout: `consciousness_agents.py`, `field_friends.py`, `shadow_oracle.py`, all `body_agents/`

**Astrology API** (Optional):
- External astrological chart data fetching
- Requires `ASTRO_API_KEY` or `ASTROLOGY_API_KEY` environment variable
- Falls back to basic calculations if unavailable
- Used in: `birth_chart.py`, `daily_energy.py`

## Python Libraries

**Core Dependencies**:
- `streamlit` - Web application framework
- `sqlalchemy` - Database ORM and models
- `swisseph` (pyswisseph) - Swiss Ephemeris astronomical calculations
- `openai` - GPT API client
- `plotly` - Interactive data visualizations
- `pandas` - Data manipulation for tracking charts

**Standard Libraries**:
- `json`, `os`, `datetime`, `hashlib` - Data handling and utilities
- `dataclasses` - Structured data models for HD calculations
- `typing` - Type hints for code clarity

## Database

**PostgreSQL** (Production):
- SQLAlchemy ORM with declarative base
- Connection via `DATABASE_URL` environment variable
- Tables: users, consciousness_entries, shadow_insights, body_interactions, field_friend_interactions, council_sessions, file_uploads, wisdom_texts
- Relationships configured with cascade delete

**JSON Files** (Development/Fallback):
- `data/users.json` - User accounts and preferences
- `data/consciousness_data.json` - Consciousness metrics
- `data/embodiment_tracking.json` - Field tracking data
- `data/wisdom_texts.json` - Spiritual text library
- `user_charts/` - Individual user HD charts

## Astronomical Data

**Swiss Ephemeris Files**:
- Expected in `./sweph` directory
- Provides high-precision planetary position calculations
- Required for professional-grade Human Design chart generation
- Used by all HD calculator implementations

## File Storage

**User Uploads**:
- ZIP file support for bulk consciousness data import
- Stored in `data/uploads/` directory
- Maximum file size: 50MB
- Supports HTML, JSON, TXT, MD formats
- Processed for Human Design chart extraction and wisdom text integration