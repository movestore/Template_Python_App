import os
import tempfile
from unittest import TestCase
from unittest.mock import patch

import pluggy
from movingpandas import TrajectoryCollection

from sdk.moveapps_execution import MoveAppsExecutor
from sdk.moveapps_pickle import MoveAppsPickle
from sdk.moveapps_spec import MoveAppsSpec, HOOK_NAMESPACE, hook_impl
from tests.config.definitions import ROOT_DIR


class TestMoveAppsExecutor(TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.output_file = os.path.join(self._tmp.name, 'output_file')

    def _execute(self, app) -> None:
        pm = pluggy.PluginManager(HOOK_NAMESPACE)
        pm.add_hookspecs(MoveAppsSpec)
        pm.register(app)
        env = {
            'SOURCE_FILE': os.path.join(ROOT_DIR, 'tests/resources/app/input2_LatLon.pickle.gz'),
            'OUTPUT_FILE': self.output_file,
            'ERROR_FILE': os.path.join(self._tmp.name, 'error_file'),
            'APP_ARTIFACTS_DIR': self._tmp.name,
        }
        with patch.dict(os.environ, env):
            MoveAppsExecutor(plugin_manager=pm).execute()

    def test_stores_an_empty_trajectory_collection_when_the_app_returns_none(self):
        # prepare
        class EmptyApp:
            @hook_impl
            def execute(self, data, config):
                return None

        # execute
        self._execute(EmptyApp())

        # verify
        actual = MoveAppsPickle.read(path=self.output_file)
        self.assertIsInstance(actual, TrajectoryCollection)
        self.assertEqual(0, len(actual.trajectories))

    def test_stores_what_the_app_returns(self):
        # prepare
        class PassThroughApp:
            @hook_impl
            def execute(self, data, config):
                return data

        # execute
        self._execute(PassThroughApp())

        # verify
        actual = MoveAppsPickle.read(path=self.output_file)
        expected = MoveAppsPickle.read(path=os.path.join(ROOT_DIR, 'tests/resources/app/input2_LatLon.pickle.gz'))
        self.assertEqual(len(expected.trajectories), len(actual.trajectories))
