
import logging

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.openapi.docs import get_swagger_ui_html
from pydantic import BaseModel, Field

from backend.integration import scan_url
from backend.history import initialize_database, get_history
from fastapi.openapi.docs import get_redoc_html

# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("sentinel_ai")


# ==================================================
# API DOCUMENTATION TAGS
# ==================================================

tags_metadata = [
    {
        "name": "General",
        "description": "Sentinel AI backend status and health monitoring."
    },
    {
        "name": "URL Detection",
        "description": "Analyze URLs and identify suspicious links."
    },
    {
        "name": "Scan History",
        "description": "Retrieve previously stored scan records."
    }
]


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="Sentinel AI",
    summary="Multi-Channel Scam Detection & Risk Explanation Engine",

    description="""
# SENTINEL AI

### Multi-Channel Scam Detection & Risk Explanation Engine

Sentinel AI is an AI-powered security platform designed to
identify suspicious URLs, fraudulent messages and potentially
malicious content.

### Current Capabilities

- URL scanning and risk classification
- Risk score generation
- Scan history management
- Backend health monitoring

### Integration

Designed to communicate with the Sentinel AI Streamlit
dashboard and additional detection modules.

**API Version:** 1.0.0
""",

    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url=None,
    redoc_url=None
)


# ==================================================
# CYBER DARK SWAGGER DOCUMENTATION
# ==================================================

@app.get("/docs", include_in_schema=False)
async def custom_swagger_docs():

    response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="Sentinel AI | API Documentation",
        swagger_ui_parameters={
            "deepLinking": True,
            "displayRequestDuration": True,
            "filter": True,
            "persistAuthorization": True,
            "syntaxHighlight": {
                "theme": "obsidian"
            }
        }
    )

    html = response.body.decode("utf-8")

    custom_css = """
    <style>

    /* GLOBAL BACKGROUND */

    html, body, .swagger-ui {
        background: #0B1220 !important;
        color: #F8FAFC !important;
    }

    .swagger-ui {
        font-family: Arial, sans-serif;
    }

    /* TOP NAVIGATION BAR */

    .swagger-ui .topbar {
        background: #0F172A !important;
        border-bottom: 1px solid #26364D;
        padding: 12px 0;
    }

    .swagger-ui .topbar-wrapper img {
        display: none;
    }

    .swagger-ui .topbar-wrapper .link {
        visibility: hidden;
        position: relative;
    }

    .swagger-ui .topbar-wrapper .link:after {
        content: "SENTINEL AI";
        visibility: visible;
        position: absolute;
        left: 0;
        top: 0;
        color: #38BDF8;
        font-size: 23px;
        font-weight: 800;
        letter-spacing: 2px;
    }

    /* MAIN TITLE */

    .swagger-ui .info .title {
        color: #F8FAFC !important;
        font-size: 32px;
        font-weight: 800;
    }

    .swagger-ui .info p,
    .swagger-ui .info li,
    .swagger-ui .info hgroup,
    .swagger-ui .info a {
        color: #CBD5E1 !important;
    }

    .swagger-ui .info a {
        color: #38BDF8 !important;
    }

    /* SERVER SECTION */

    .swagger-ui .scheme-container {
        background: #111C2F !important;
        box-shadow: none !important;
        border: 1px solid #26364D;
        border-radius: 10px;
    }

    /* ENDPOINT SECTION HEADINGS */

    .swagger-ui .opblock-tag {
        color: #F8FAFC !important;
        border-bottom: 1px solid #26364D;
    }

    .swagger-ui .opblock-tag small {
        color: #94A3B8 !important;
    }

    /* ENDPOINT CARDS */

    .swagger-ui .opblock {
        background: #111C2F !important;
        border-radius: 10px !important;
        margin-bottom: 14px;
    }

    .swagger-ui .opblock-summary {
        border-color: #26364D !important;
    }

    .swagger-ui .opblock-summary-description,
    .swagger-ui .opblock-summary-path {
        color: #E2E8F0 !important;
    }

    /* GET ENDPOINTS - GREEN */

    .swagger-ui .opblock.opblock-get {
        border-color: #22C55E !important;
    }

    .swagger-ui .opblock.opblock-get .opblock-summary-method {
        background: #16A34A !important;
    }

    /* POST ENDPOINTS - BLUE */

    .swagger-ui .opblock.opblock-post {
        border-color: #0284C7 !important;
    }

    .swagger-ui .opblock.opblock-post .opblock-summary-method {
        background: #0284C7 !important;
    }

    /* EXPANDED ENDPOINT CONTENT */

    .swagger-ui .opblock-body,
    .swagger-ui .opblock-section-header {
        background: #172338 !important;
    }

    .swagger-ui .opblock-section-header h4,
    .swagger-ui label,
    .swagger-ui h4,
    .swagger-ui h3,
    .swagger-ui td,
    .swagger-ui th,
    .swagger-ui p {
        color: #E2E8F0 !important;
    }

    /* INPUT FIELDS */

    .swagger-ui input,
    .swagger-ui textarea,
    .swagger-ui select {
        background: #0B1220 !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 5px;
    }

    /* BUTTONS */

    .swagger-ui .btn {
        border-color: #38BDF8 !important;
        color: #38BDF8 !important;
    }

    .swagger-ui .btn.execute {
        background: #0284C7 !important;
        color: #FFFFFF !important;
        border: none !important;
    }

    .swagger-ui .btn.cancel {
        background: #334155 !important;
        color: #FFFFFF !important;
    }

    /* RESPONSE SECTION */

    .swagger-ui .responses-inner {
        background: #111C2F !important;
    }

    .swagger-ui .response-col_status,
    .swagger-ui .response-col_description {
        color: #E2E8F0 !important;
    }

    .swagger-ui .highlight-code,
    .swagger-ui .microlight {
        background: #080F1C !important;
        color: #7DD3FC !important;
    }

    /* MODEL SECTION */

    .swagger-ui section.models {
        background: #111C2F !important;
        border: 1px solid #26364D;
        border-radius: 10px;
    }

    .swagger-ui .model-title,
    .swagger-ui .model,
    .swagger-ui .model-box {
        color: #E2E8F0 !important;
    }

    /* LINKS */

    .swagger-ui a {
        color: #38BDF8 !important;
    }

    /* MARKDOWN TEXT */

    .swagger-ui .markdown p,
    .swagger-ui .markdown li {
        color: #CBD5E1 !important;
    }

    /* SCHEMAS AND TABLES */

    .swagger-ui table thead tr th {
        color: #38BDF8 !important;
    }

    .swagger-ui table tbody tr td {
        border-color: #26364D !important;
    }

    /* SCROLLBAR */

    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #0B1220;
    }

    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #38BDF8;
    }

/* =========================================
   SENTINEL AI - DARK SCHEMAS SECTION
========================================= */

/* Main schemas container */
.swagger-ui section.models {
    background: #0F172A !important;
    border: 1px solid #26364D !important;
    border-radius: 12px !important;
}

/* Individual schema rows */
.swagger-ui section.models .model-container {
    background: #111C2F !important;
    border: none !important;
    margin: 12px !important;
    border-radius: 8px !important;
}

/* Schema buttons - remove white backgrounds */
.swagger-ui section.models .model-box-control,
.swagger-ui section.models button,
.swagger-ui section.models .model-box-control:hover,
.swagger-ui section.models .model-box-control:focus {
    background: #111C2F !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: none !important;
}

/* Schema names */
.swagger-ui section.models .model-title,
.swagger-ui section.models .model-title span,
.swagger-ui section.models .model-box,
.swagger-ui section.models .model {
    color: #FFFFFF !important;
    background: #111C2F !important;
}

/* Object type and schema properties */
.swagger-ui section.models .model,
.swagger-ui section.models .property,
.swagger-ui section.models .prop,
.swagger-ui section.models .property.primitive {
    color: #CBD5E1 !important;
}

/* Schema arrows and expand controls */
.swagger-ui section.models .model-toggle {
    color: #38BDF8 !important;
}

/* Schema type labels */
.swagger-ui section.models .model-hint,
.swagger-ui section.models .prop-type {
    color: #38BDF8 !important;
}

/* Expand all button */
.swagger-ui section.models .model-box-control span {
    color: #38BDF8 !important;
    background: transparent !important;
}
/* SCHEMA TEXT - PURE WHITE */

.swagger-ui section.models .model-title,
.swagger-ui section.models .model-title *,
.swagger-ui section.models .model-box-control,
.swagger-ui section.models .model-box-control *,
.swagger-ui section.models .model-box,
.swagger-ui section.models .model,
.swagger-ui section.models .model span {
    color: #FFFFFF !important;
}

/* Expand All text */
.swagger-ui section.models .model-box-control span {
    color: #FFFFFF !important;
    background: transparent !important;
}

/* =====================================
   FORCE WHITE SCHEMA TEXT
===================================== */

/* Schema name buttons */
.swagger-ui .models .model-container button,
.swagger-ui .models .model-container .model-box-control {
    background-color: #111C2F !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: none !important;
}

/* Force every text element inside schema controls to white */
.swagger-ui .models .model-container button *,
.swagger-ui .models .model-container .model-box-control *,
.swagger-ui .models .model-container .model-title,
.swagger-ui .models .model-container .model-title *,
.swagger-ui .models .model-container .model-hint,
.swagger-ui .models .model-container .prop-type {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    background-color: transparent !important;
}

/* Schema cards */
.swagger-ui section.models,
.swagger-ui section.models .model-container,
.swagger-ui section.models .model-box {
    background-color: #111C2F !important;
    color: #FFFFFF !important;
}

/* Schema expand arrows */
.swagger-ui .models .model-toggle {
    color: #38BDF8 !important;
}

    </style>
    """

    html = html.replace("</head>", custom_css + "</head>")

    return HTMLResponse(content=html)

# ==================================================
# CUSTOM REDOC - CYBER DARK THEME
# ==================================================





@app.get("/redoc", include_in_schema=False)
async def custom_redoc_docs():

    import json
    from html import escape

    theme = {
        "colors": {
            "primary": {"main": "#0284C7"},
            "text": {
                "primary": "#1E293B",
                "secondary": "#475569"
            },
            "http": {
                "get": "#16A34A",
                "post": "#0284C7",
                "put": "#D97706",
                "delete": "#DC2626"
            }
        },
        "sidebar": {
            "backgroundColor": "#0F172A",
            "textColor": "#E2E8F0",
            "activeTextColor": "#38BDF8"
        },
        "rightPanel": {
            "backgroundColor": "#080F1C",
            "textColor": "#F8FAFC"
        },
        "schema": {
            "nestedBackground": "#E2E8F0",
            "linesColor": "#94A3B8",
            "typeNameColor": "#0F172A",
            "typeTitleColor": "#0F172A"
        },
        "typography": {
            "fontFamily": "Arial, sans-serif",
            "fontSize": "14px"
        }
    }

    response = get_redoc_html(
        openapi_url=app.openapi_url,
        title="Sentinel AI | API Reference"
    )

    html = response.body.decode("utf-8")

    theme_json = escape(json.dumps(theme), quote=True)

    html = html.replace(
        "<redoc ",
        f'<redoc theme="{theme_json}" ',
        1
    )

    return HTMLResponse(content=html)


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

initialize_database()


# ==================================================
# REQUEST MODEL
# ==================================================

class URLRequest(BaseModel):

    url: str = Field(
        ...,
        min_length=1,
        description="URL that needs to be analyzed.",
        examples=["https://www.google.com"]
    )


# ==================================================
# GENERAL ENDPOINTS
# ==================================================

@app.get(
    "/",
    tags=["General"],
    summary="API Welcome"
)
def home():

    return {
        "success": True,
        "message": "Welcome to Sentinel AI API",
        "service": "Sentinel AI",
        "version": "1.0.0",
        "status": "online"
    }


@app.get(
    "/health",
    tags=["General"],
    summary="Backend Health Check"
)
def health_check():

    return {
        "success": True,
        "status": "healthy",
        "service": "Sentinel AI Backend",
        "version": "1.0.0"
    }


# ==================================================
# URL DETECTION ENDPOINT
# ==================================================

@app.post(
    "/scan/url",
    tags=["URL Detection"],
    summary="Scan a Suspicious URL",
    description="""
Submit a URL for analysis.

The backend analyzes the URL and returns its
classification, risk score and detection information.
"""
)
def scan_url_api(request: URLRequest):

    try:

        result = scan_url(request.url.strip())

        return result

    except Exception:

        logger.exception("URL scanning failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while scanning the URL."
        )


# ==================================================
# SCAN HISTORY ENDPOINT
# ==================================================

@app.get(
    "/history",
    tags=["Scan History"],
    summary="Retrieve Scan History"
)
def scan_history(

    limit: int = Query(
        default=50,
        ge=1,
        le=100,
        description="Maximum number of scan records to retrieve."
    )

):

    try:

        return get_history(limit=limit)

    except Exception:

        logger.exception("Unable to retrieve scan history")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve scan history."
        )
