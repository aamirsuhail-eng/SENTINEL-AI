
"""
SENTINEL AI - Emergency Response Assistant

Provides practical response steps based on the user's
reported interaction with a suspected scam.

Includes official Indian cybercrime reporting resources.
"""


EMERGENCY_RESPONSES = {

    "otp_shared": {
        "title": "OTP Shared - Secure Your Account",
        "urgency": "Critical",
        "steps": [
            "Contact your bank or service provider immediately "
            "using its official phone number or app.",

            "Ask the provider to secure or block affected "
            "banking services if necessary.",

            "Change your banking and account passwords using "
            "the official app or website.",

            "Check recent transactions and report any "
            "unauthorized activity immediately.",

            "Never share another OTP, PIN, password or "
            "verification code with anyone."
        ]
    },

    "clicked_link": {
        "title": "Suspicious Link Clicked - Secure Your Device",
        "urgency": "High",
        "steps": [
            "Close the suspicious website or webpage.",

            "Do not enter passwords, OTPs, card details or "
            "personal information on that website.",

            "If you entered login credentials, change the "
            "affected password through the official website "
            "or app.",

            "If you downloaded an unknown file or app, avoid "
            "opening it and remove it safely.",

            "Check your accounts for unusual activity and "
            "contact your bank if financial details were exposed."
        ]
    },

    "money_transferred": {
        "title": "Money Transferred - Report Immediately",
        "urgency": "Critical",
        "steps": [
            "Immediately contact your bank or payment provider "
            "through its official customer support channel.",

            "Report the fraudulent transaction and request "
            "urgent assistance to stop or trace it.",

            "Call India's National Cyber Crime Helpline "
            "1930 as soon as possible.",

            "Submit a complaint through the official portal: "
            "https://cybercrime.gov.in/",

            "Keep the transaction ID, payment receipt, "
            "screenshots and suspicious phone number as evidence.",

            "Do not send additional money to anyone promising "
            "guaranteed recovery of your funds."
        ]
    },

    "personal_info_shared": {
        "title": "Personal Information Shared - Protect Your Identity",
        "urgency": "High",
        "steps": [
            "Identify what information you shared, such as "
            "your address, phone number, identity details "
            "or banking information.",

            "If banking or card information was exposed, "
            "contact your bank immediately.",

            "Change passwords for any affected accounts "
            "using official websites or apps.",

            "Enable two-factor authentication wherever available.",

            "Watch for suspicious calls, messages, account "
            "access attempts and unauthorized transactions.",

            "Preserve evidence and report suspected cyber fraud "
            "through official reporting channels."
        ]
    },

    "not_interacted": {
        "title": "No Interaction - Stay Protected",
        "urgency": "Preventive",
        "steps": [
            "Do not click suspicious links or attachments.",

            "Never share OTPs, passwords, PINs or banking details.",

            "Do not transfer money in response to suspicious messages.",

            "Block or report the suspicious sender.",

            "Keep the original message or a screenshot as evidence."
        ]
    }
}


OFFICIAL_RESOURCES = {
    "national_cybercrime_helpline": {
        "name": "National Cyber Crime Helpline",
        "number": "1930",
        "purpose": "Reporting financial cyber fraud"
    },

    "national_cybercrime_portal": {
        "name": "National Cyber Crime Reporting Portal",
        "website": "https://cybercrime.gov.in/",
        "purpose": "Register online cybercrime complaints"
    },

    "emergency_police_helpline": {
        "name": "Emergency Police Helpline",
        "number": "112",
        "purpose": "Immediate police assistance"
    }
}


def get_emergency_response(incident_type):
    """
    Returns emergency guidance for the user's reported action.

    Supported incident types:
    otp_shared
    clicked_link
    money_transferred
    personal_info_shared
    not_interacted
    """

    if not isinstance(incident_type, str):
        raise ValueError("Incident type must be a string.")

    incident_type = incident_type.strip().lower()

    if incident_type not in EMERGENCY_RESPONSES:
        raise ValueError(
            "Unsupported incident type. Choose one of: "
            + ", ".join(EMERGENCY_RESPONSES.keys())
        )

    response = EMERGENCY_RESPONSES[incident_type]

    reporting_guidance = [
        "For financial cyber fraud, call 1930 immediately.",
        "Register an online complaint through the official "
        "National Cyber Crime Reporting Portal.",
        "For immediate police assistance, call 112.",
        "Preserve transaction IDs, screenshots, messages "
        "and other relevant evidence."
    ]

    return {
        "incident_type": incident_type,
        "title": response["title"],
        "urgency": response["urgency"],
        "steps": response["steps"],
        "official_resources": OFFICIAL_RESOURCES,
        "reporting_guidance": reporting_guidance,
        "disclaimer": (
            "These are general safety steps. Contact your "
            "bank or the appropriate official authority for "
            "case-specific assistance. Recovery of lost money "
            "is not guaranteed."
        )
    }
