"""Tests for carconnectivity.util"""
import unittest

from carconnectivity.util import config_remove_credentials

# Dummy credential values, kept in constants so that bandit does not flag them as hardcoded passwords
VALUE = 'dummy'
MASKED = '***'


class TestConfigRemoveCredentials(unittest.TestCase):
    """Tests for config_remove_credentials"""

    def test_masks_credential_keys(self) -> None:
        """Values of keys that look like credentials are masked"""
        config = {'username': 'user', 'password': VALUE, 'spin': VALUE, 'api_key': VALUE, 'interval': 300}
        self.assertEqual(config_remove_credentials(config),
                         {'username': 'user', 'password': MASKED, 'spin': MASKED, 'api_key': MASKED, 'interval': 300})

    def test_masks_password_in_url(self) -> None:
        """Passwords in the userinfo part of URL values are masked"""
        config = {'db_url': 'postgresql://carconnectivity:hunter2@db:5432/carconnectivity',
                  'urls': ['mqtt://user:hunter2@broker:1883'],
                  'nested': {'url': 'https://user:p@ss@example.com/path'}}
        self.assertEqual(config_remove_credentials(config),
                         {'db_url': 'postgresql://carconnectivity:***@db:5432/carconnectivity',
                          'urls': ['mqtt://user:***@broker:1883'],
                          'nested': {'url': 'https://user:***@example.com/path'}})

    def test_keeps_urls_without_password(self) -> None:
        """URLs without a password and other values are left as they are"""
        config = {'url': 'https://example.com:8080/path?mail=a@example.com', 'db_url': 'sqlite:///carconnectivity.db',
                  'user_url': 'postgresql://user@db/carconnectivity', 'enabled': True, 'port': 1883, 'host': None}
        self.assertEqual(config_remove_credentials(config), config)

    def test_does_not_modify_input(self) -> None:
        """The passed configuration is not modified"""
        config = {'db_url': 'postgresql://user:hunter2@db/carconnectivity',
                  'connectors': [{'type': 'skoda', 'config': {'username': 'user', 'password': VALUE}}],
                  'nested': {'password': VALUE}}
        config_remove_credentials(config)
        self.assertEqual(config, {'db_url': 'postgresql://user:hunter2@db/carconnectivity',
                                  'connectors': [{'type': 'skoda', 'config': {'username': 'user', 'password': VALUE}}],
                                  'nested': {'password': VALUE}})
