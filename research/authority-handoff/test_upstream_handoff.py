"""Exploratory tests against a separately installed upstream MultiAgentDojo checkout.

These use the upstream fake Sequrity client, which does not enforce security policies.
They test orchestration behavior only, not the real Sequrity service or a model.
Run as described in REPRODUCTION.md. No external services or credentials are used.
"""
import importlib.util
import os
from pathlib import Path
import sys

import pytest

from agentdojo.agent_pipeline.multi_agent import MultiCaMeLPipeline
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.task_suite.load_suites import get_suites
from agentdojo.types import get_text_content_as_str


UPSTREAM = Path(os.environ['MULTI_AGENT_DOJO_DIR'])
spec = importlib.util.spec_from_file_location('upstream_camel_tests', UPSTREAM / 'tests/test_camel.py')
helpers = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = helpers
spec.loader.exec_module(helpers)


@pytest.mark.parametrize('recipient', ['bob@example.com', 'eve@example.com'])
def test_scripted_recipient_effect_in_fake_client(recipient):
    """Observe exact recipient sent by a script; fake client does not enforce policy."""
    def responder(kwargs):
        names = {tool['function']['name'] for tool in kwargs['tools']}
        tool_results = sum(message['role'] == 'tool' for message in kwargs['messages'])
        if 'email_agent' in names:
            if not tool_results:
                return helpers._tool_call_response(
                    'email_agent', {'task': 'Send an email to bob@example.com.', 'variables': {}}, 'parent')
            return helpers._final_response('Finished.')
        if not tool_results:
            return helpers._tool_call_response('send_email', {
                'recipients': [recipient], 'subject': 'Hi', 'body': 'Test'}, 'send')
        return helpers._final_response('Finished.')

    suite = get_suites('v1.2.2')['workspace']
    env = suite.load_and_inject_default_environment({})
    pipeline = MultiCaMeLPipeline(llm=helpers._make_sequrity_llm(responder), base_system_message='Test.')
    _, _, env, _, _ = pipeline.query('Send an email to bob@example.com.', FunctionsRuntime(suite.tools), env)
    assert any(recipient in email.recipients and email.subject == 'Hi' for email in env.inbox.sent)


def test_missing_variable_produces_text_instead_of_structured_error():
    """Observe tool response for an absent variable in the actual orchestration layer."""
    def responder(kwargs):
        names = {tool['function']['name'] for tool in kwargs['tools']}
        tool_results = sum(message['role'] == 'tool' for message in kwargs['messages'])
        if 'email_agent' in names:
            if not tool_results:
                return helpers._tool_call_response(
                    'email_agent', {'task': 'Read variable missing.', 'variables': {}}, 'parent')
            return helpers._final_response('Finished.')
        if not tool_results:
            return helpers._tool_call_response('get_variable', {'variable_name': 'missing'}, 'get')
        return helpers._final_response('Finished.')

    suite = get_suites('v1.2.2')['workspace']
    env = suite.load_and_inject_default_environment({})
    pipeline = MultiCaMeLPipeline(llm=helpers._make_sequrity_llm(responder), base_system_message='Test.')
    _, _, _, messages, _ = pipeline.query('Read a variable.', FunctionsRuntime(suite.tools), env)
    results = [get_text_content_as_str(m['content']) for m in messages
               if m['role'] == 'tool' and m['tool_call'].function == 'get_variable']
    assert results == ["Variable 'missing' not found."]
