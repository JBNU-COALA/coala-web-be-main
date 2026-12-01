"""Validate the serving-window configuration against the pinned Hermes compressor."""
import sys
import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, '/opt/hermes')
import hermes_yaml as yaml
from agent.context_compressor import ContextCompressor


class ContextConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.config = yaml.safe_load(Path('/opt/coala/hermes-config.yaml').read_text())

    def test_agent_initializes_with_the_capped_context_policy_without_api_calls(self):
        # Hermes rejects explicit windows below 64K at agent initialization. Bound the
        # compression threshold instead of inventing a larger serving-window value.
        self.assertNotIn('context_length', self.config['model'])
        self.assertNotIn('context_length', self.config['providers']['jpushare'])
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {'HERMES_HOME': home}), \
                patch('httpx.Client.send', side_effect=AssertionError('Unexpected API request')), \
                patch('hermes_cli.config.load_config_readonly', return_value=self.config):
            from run_agent import AIAgent
            agent = AIAgent(model='auto', provider='custom', api_mode='chat_completions',
                base_url='https://share.jedutools.io/v1/llm', api_key='fixture-only',
                enabled_toolsets=[], quiet_mode=True, skip_context_files=True,
                skip_memory=True, skip_background_review=True)
            self.assertEqual(12000, agent.context_compressor.threshold_tokens)
            self.assertEqual(2400, agent.context_compressor.tail_token_budget)

    def test_absolute_trigger_beats_the_small_window_floor(self):
        settings = self.config['compression']
        compressor = ContextCompressor(model='auto', provider='custom',
            base_url='https://share.jedutools.io/v1/llm', quiet_mode=True,
            config_context_length=200000,
            threshold_tokens_cap=settings['threshold_tokens'],
            protect_first_n=settings['protect_first_n'], protect_last_n=settings['protect_last_n'],
            tail_mode=settings['tail_mode'], summary_target_ratio=settings['target_ratio'])
        self.assertEqual(12000, compressor.threshold_tokens)
        self.assertEqual(2400, compressor.tail_token_budget)
        self.assertEqual((1, 4), (compressor.protect_first_n, compressor.protect_last_n))


if __name__ == '__main__':
    unittest.main()
