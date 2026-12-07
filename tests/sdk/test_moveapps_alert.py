import json
import os
import tempfile
from unittest import TestCase
from unittest.mock import patch

import pluggy

from sdk import moveapps_alert
from sdk.moveapps_execution import MoveAppsExecutor
from sdk.moveapps_io import MoveAppsIo
from sdk.moveapps_spec import MoveAppsSpec, HOOK_NAMESPACE, hook_impl
from tests.config.definitions import ROOT_DIR


class TestMoveAppsAlert(TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = self._tmp.name
        moveapps_alert.reset()

    def _read_state(self):
        with open(os.path.join(self.tmp, moveapps_alert.ALERT_STATE_FILE_NAME)) as state_file:
            return json.load(state_file)

    def test_writes_not_met_without_alert(self):
        # prepare
        moveapps_alert.reset()

        # execute
        moveapps_alert.write(self.tmp)

        # verify
        self.assertEqual({'met': False}, self._read_state())

    def test_writes_met_with_text(self):
        # execute
        MoveAppsIo.alert('Animal entered the area')
        moveapps_alert.write(self.tmp)

        # verify
        self.assertEqual({'met': True, 'text': 'Animal entered the area'}, self._read_state())

    def test_rejects_non_string_text(self):
        with self.assertRaises(TypeError):
            MoveAppsIo.alert(1)

    def test_executor_writes_the_state_after_the_app(self):
        # prepare
        class AlertingApp:
            @hook_impl
            def execute(self, data, config):
                MoveAppsIo.alert('x')
                return data

        pm = pluggy.PluginManager(HOOK_NAMESPACE)
        pm.add_hookspecs(MoveAppsSpec)
        pm.register(AlertingApp())
        env = {
            'SOURCE_FILE': os.path.join(ROOT_DIR, 'tests/resources/app/input2_LatLon.pickle.gz'),
            'OUTPUT_FILE': os.path.join(self.tmp, 'output.pickle.gz'),
            'APP_ARTIFACTS_DIR': self.tmp,
        }

        # execute
        with patch.dict(os.environ, env):
            MoveAppsExecutor(plugin_manager=pm).execute()

        # verify
        self.assertEqual({'met': True, 'text': 'x'}, self._read_state())
