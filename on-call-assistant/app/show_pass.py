"""Show who we are when we call another agent.

The pass is the one of whoever runs this code: you on your laptop, the agent
itself once deployed. ADK adds it when it reads the card of the other agent, and
when it asks its question.

We ask for a new pass each time. The pass of a deployed agent goes with a
certificate that changes every day, and an older one would be refused.
"""

import asyncio

import google.auth
from a2a.client import ClientCallContext
from google.adk.a2a.agent import (
    A2aCardRequestConfig,
    A2aRemoteAgentConfig,
    CardRequestInterceptor,
    RequestInterceptor,
)
from google.auth.transport.requests import Request


def _new_pass() -> dict[str, str]:
    me, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    me.refresh(Request())
    return {"Authorization": f"Bearer {me.token}"}


async def _with_the_card(_context):
    return A2aCardRequestConfig(headers=await asyncio.to_thread(_new_pass))


async def _with_the_question(_context, message, params):
    headers = await asyncio.to_thread(_new_pass)
    params.client_call_context = ClientCallContext(service_parameters=headers)
    return message, params


SHOW_PASS = A2aRemoteAgentConfig(
    card_request_interceptors=[CardRequestInterceptor(before_request=_with_the_card)],
    request_interceptors=[RequestInterceptor(before_request=_with_the_question)],
)
