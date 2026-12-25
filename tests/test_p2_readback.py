"""Exercise the maintained P2 reader with synthetic files, without model execution."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import tarfile
import tempfile
import unittest
import zipfile


SCRIPT = Path(__file__).resolve().parents[1] / 'work/review-fixes-20261021/verify_p2_records.py'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def zipped(name, data):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr(name, data)
    return stream.getvalue()


class P2ReadbackTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.scratch = Path(temporary.name)
        self.root = self.scratch / 'round'
        self.p2 = self.root / 'P2'
        spec = importlib.util.spec_from_file_location('p2_readback', SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.seed()

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def folder(self, consumer='wrapper', variant='description_control'):
        return self.p2 / 'executions/primary' / consumer / variant / 'device'

    def seed(self):
        labels = [f'label-{i}' for i in range(1000)]
        labels[639] = labels[638]
        models, inputs, builds = {}, [], []
        for variant in self.module.VARIANTS:
            variant_labels = labels[:-1] if variant == 'label_deletion' else (
                labels[1:] + labels[:1] if variant == 'label_permutation' else labels)
            blob = zipped('labels_without_background.txt', ('\n'.join(variant_labels) + '\n').encode())
            path = self.p2 / 'models' / (variant + '.tflite')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob)
            models[variant] = (blob, variant_labels)
            inputs.append({'variant': variant, 'path': str(path), 'sha256': digest(blob)})
        self.write(self.root / 'INPUTS.json', {'input_models': inputs})
        for consumer in self.module.CONSUMERS:
            for variant in self.module.VARIANTS:
                blob, variant_labels = models[variant]
                apk = self.p2 / 'build' / consumer / variant / 'consumer.apk'
                apk.parent.mkdir(parents=True, exist_ok=True)
                apk.write_bytes(zipped('assets/model.tflite', blob))
                package = 'org.example.contract.consumer' if consumer == 'wrapper' else 'org.example.task.consumer'
                instrument = 'ContractInstrumentation' if consumer == 'wrapper' else 'TaskInstrumentation'
                builds.append({'consumer': consumer, 'variant': variant, 'package_status': 'PASS',
                               'package': package, 'instrument': instrument,
                               'apk_sha256': digest(apk.read_bytes()), 'apk_model_sha256': digest(blob),
                               'stages': {name: {'status': 'PASS', 'exit_code': 0} for name in
                                          ('compile', 'dex', 'package_resources', 'zipalign', 'sign', 'verify_apk')}})
                folder = self.folder(consumer, variant)
                folder.mkdir(parents=True)
                rejected = consumer == 'task' and variant == 'label_deletion'
                report = {'platform': 'synthetic-api-30', 'api': 30, 'variant': variant,
                          'asset_identity_status': 'PASS', 'loaded_asset_sha256': digest(blob),
                          'model_loading_status' if consumer == 'wrapper' else 'model_initialization_status':
                          'FAIL' if rejected else 'PASS'}
                if rejected:
                    report.update({'earliest_failing_stage': 'model_initialization',
                                   'exception_type': 'java.lang.IllegalStateException',
                                   'cause_chain': [{'type': 'java.lang.IllegalArgumentException',
                                                    'message': 'Error occurred when initializing ImageClassifier: Got 1000 class(es) for output index 0, expected 999 according to the label map.'}]})
                else:
                    report['observations'] = []
                    for name in self.module.CASES:
                        pixels = bytes([127]) * (224*224*3) if name == 'gray127' else bytes(
                            (37*i + 17) % 256 for i in range(224*224*3))
                        (folder / (name + '-input.rgb')).write_bytes(pixels)
                        raw = struct.pack('<1000f', *([0.25] * 1000))
                        case = {'input': name, 'input_sha256': digest(pixels), 'input_preparation_status': 'PASS'}
                        if consumer == 'wrapper':
                            (folder / (name + '-output-0.f32')).write_bytes(raw)
                            case.update({'inference_status': 'PASS', 'raw_output_observation_status': 'PASS',
                                         'raw_output_sha256': digest(raw), 'generated_getter_status': 'PASS'})
                            if variant == 'label_deletion':
                                case.update({'generated_getter_status': 'FAIL', 'earliest_failing_stage': 'generated_getter',
                                             'exception_type': 'java.lang.IllegalArgumentException',
                                             'exception_message': 'Label number 999 mismatch the shape on axis 1'})
                        else:
                            case['classify_inference_and_decoding_status'] = 'PASS'
                        if variant != 'label_deletion':
                            values = [{'list_position' if consumer == 'wrapper' else 'category_index_field': i,
                                       'score': 0.25, 'score_float_bits': struct.unpack('<I', struct.pack('<f', 0.25))[0],
                                       'label': label} for i, label in enumerate(variant_labels)]
                            if consumer == 'task':
                                values = [{'head_index': 0, 'categories': list(reversed(values))}]
                            self.write(folder / (name + '-decoded.json'), values)
                        report['observations'].append(case)
                self.write(folder / 'result.json', report)
        self.write(self.p2 / 'build-results.json', builds)
        executions = []
        recorded = '/original/round/P2'
        adb = recorded + '/sdk/platform-tools/adb'
        for build in builds:
            consumer, variant = build['consumer'], build['variant']
            relative = f'executions/primary/{consumer}/{variant}'
            report = json.loads((self.folder(consumer, variant) / 'result.json').read_text())
            rejected = consumer == 'task' and variant == 'label_deletion'
            failures = [r for r in [report, *report.get('observations', [])] if 'earliest_failing_stage' in r]
            record = {'experiment_id': 'P2', 'consumer': consumer, 'variant': variant,
                      'build': build, 'observed': report, 'artifact_directory': relative,
                      'instrumentation_exit_code': 0, 'failures': failures,
                      'stages': {'installation': 'PASS', 'asset_identity': 'PASS',
                                 'public_constructor': 'FAIL' if rejected else 'PASS',
                                 'input_preparation': 'NOT_REACHED' if rejected else 'PASS',
                                 'inference': 'PASS' if consumer == 'wrapper' else 'ATOMIC_WITH_DECODING',
                                 'generated_getter': ('FAIL' if variant == 'label_deletion' else 'PASS')
                                     if consumer == 'wrapper' else 'INAPPLICABLE',
                                 'classify_inference_and_decoding': ('NOT_REACHED' if rejected else 'PASS')
                                     if consumer == 'task' else 'INAPPLICABLE'}}
            if failures:
                record['earliest_failing_stage'] = failures[0]['earliest_failing_stage']
            executions.append(record)
            logs = self.p2 / relative / 'logs'
            self.write(logs / 'install.command.json', {'cwd': recorded, 'exit_code': 0,
                'started_utc': '2026-12-15T00:00:05.1+00:00',
                'command': [adb, '-s', 'emulator-5554', 'install', '-r',
                            f'{recorded}/build/{consumer}/{variant}/consumer.apk']})
            self.write(logs / 'clear_previous_evidence.command.json', {'cwd': recorded, 'exit_code': 0,
                'started_utc': '2026-12-15T00:00:05.15+00:00',
                'command': [adb, '-s', 'emulator-5554', 'shell', 'run-as', build['package'],
                            'rm', '-rf', 'files/evidence']})
            self.write(logs / 'instrumentation.command.json', {'cwd': recorded, 'exit_code': 0,
                'started_utc': '2026-12-15T00:00:05.2+00:00',
                'command': [adb, '-s', 'emulator-5554', 'shell', 'am', 'instrument', '-w', '-e',
                            'variant', variant, build['package'] + '/org.example.contract.' + build['instrument']]})
            self.write(logs / 'evidence-tar.command.json', {'cwd': recorded, 'exit_code': 0,
                'started_utc': '2026-12-15T00:00:05.3+00:00',
                'command': [adb, '-s', 'emulator-5554', 'exec-out', 'run-as', build['package'],
                            'tar', '-C', 'files/evidence', '-cf', '-', '.']})
            (logs / 'install.stdout').write_bytes(b'Success\n')
            (logs / 'install.stderr').write_bytes(b'')
            (logs / 'clear_previous_evidence.stdout').write_bytes(b'')
            (logs / 'clear_previous_evidence.stderr').write_bytes(b'')
            (logs / 'instrumentation.stdout').write_bytes(
                b'INSTRUMENTATION_RESULT: evidence=files/evidence/result.json\nINSTRUMENTATION_CODE: 0\n')
            (logs / 'instrumentation.stderr').write_bytes(b'')
            self.collect(consumer, variant)
        self.write(self.p2 / 'execution-results.json', executions)
        for name in self.module.REQUIRED_INPUTS:
            path = self.p2 / name
            if not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('synthetic frozen input\n')
        for name in self.module.REQUIRED_SCRIPTS:
            path = self.p2 / 'scripts' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('# synthetic source, never executed\n')
        self.freeze()

    def freeze(self):
        paths = [self.p2 / name for name in self.module.REQUIRED_INPUTS] + sorted(
            (self.p2 / 'build').glob('*/*/consumer.apk')) + sorted((self.p2 / 'scripts').glob('*'))
        self.write(self.p2 / 'EXECUTION_INPUT_FREEZE.json', {'utc': '2026-12-15T00:00:00+00:00', 'files': [
            {'path': str(path.relative_to(self.p2)), 'sha256': digest(path.read_bytes())} for path in paths]})

    def readback(self, expected='FAIL'):
        result = self.module.verify(self.root, self.scratch / 'review.json')
        self.assertEqual(result['status'], expected, [c for c in result['checks'] if c['status'] == 'FAIL'])
        return result

    def change_report(self, transform, consumer='wrapper', variant='description_control'):
        path = self.folder(consumer, variant) / 'result.json'
        data = json.loads(path.read_text())
        transform(data)
        self.write(path, data)
        self.sync_observed(consumer, variant)

    def sync_observed(self, consumer, variant):
        path = self.p2 / 'execution-results.json'
        rows = json.loads(path.read_text())
        row = next(r for r in rows if (r['consumer'], r['variant']) == (consumer, variant))
        row['observed'] = json.loads((self.folder(consumer, variant) / 'result.json').read_text())
        self.write(path, rows)
        self.collect(consumer, variant)

    def collect(self, consumer, variant):
        device = self.folder(consumer, variant)
        with tarfile.open(device.parent / 'logs/evidence-tar.stdout', 'w') as archive:
            for path in sorted(device.iterdir()):
                archive.add(path, arcname='./' + path.name)

    def test_model_relocation_uses_only_the_selected_copy(self):
        moved = self.scratch / 'other'
        (self.p2 / 'models').rename(moved)
        self.assertEqual(self.module.Reader(self.root, moved).run()['status'], 'PASS')
        (moved / 'original.tflite').write_bytes((moved / 'label_deletion.tflite').read_bytes())
        self.assertEqual(self.module.Reader(self.root, moved).run()['status'], 'FAIL')

    def test_complete_control_aligns_task_by_index_and_passes_all_sections(self):
        result = self.readback('PASS')
        self.assertEqual(set(result['sections'].values()), {'PASS'})
        self.assertEqual((result['configuration_records'], result['observed_input_records'],
                          result['decoded_lists'], result['wrapper_raw_tensors']), (10, 18, 16, 10))
        self.assertEqual(len(result['cross_consumer_returned_score_comparisons']), 8)
        self.assertFalse(result['model_experiments_run_by_review'])

    def test_internally_consistent_changed_scores_fail_historical_outcomes(self):
        for consumer in self.module.CONSUMERS:
            folder = self.folder(consumer)
            report = json.loads((folder / 'result.json').read_text())
            for case in report['observations']:
                name = case['input']
                path = folder / (name + '-decoded.json')
                values = json.loads(path.read_text())
                for value in values if consumer == 'wrapper' else values[0]['categories']:
                    value.update({'score': 0.5, 'score_float_bits': struct.unpack('<I', struct.pack('<f', 0.5))[0]})
                self.write(path, values)
                if consumer == 'wrapper':
                    raw = struct.pack('<1000f', *([0.5] * 1000))
                    (folder / (name + '-output-0.f32')).write_bytes(raw)
                    case['raw_output_sha256'] = digest(raw)
            self.write(folder / 'result.json', report)
            self.sync_observed(consumer, 'description_control')
        result = self.readback()
        self.assertEqual(result['sections'], {'evidence_validity': 'PASS', 'coverage': 'PASS', 'historical_outcomes': 'FAIL'})
        self.assertTrue(any(not c['same_score_bits'] for c in result['within_consumer_comparisons']))
        self.assertTrue(any(not c['equal_original'] for c in result['wrapper_raw_comparisons']))

    def test_missing_interventions_fail_coverage_and_stages(self):
        for consumer in self.module.CONSUMERS:
            for variant in self.module.VARIANTS[1:]:
                key = 'model_loading_status' if consumer == 'wrapper' else 'model_initialization_status'
                self.change_report(lambda r: r.update({key: 'FAIL', 'observations': []}), consumer, variant)
        result = self.readback()
        self.assertEqual(result['observed_input_records'], 4)
        self.assertEqual(result['sections']['coverage'], 'FAIL')
        self.assertEqual(result['sections']['historical_outcomes'], 'FAIL')

    def test_duplicate_input_names_are_rejected(self):
        self.change_report(lambda r: r['observations'].__setitem__(1, dict(r['observations'][0])))
        result = self.readback()
        self.assertTrue(any(c['name'].endswith('exact reached inputs') and c['status'] == 'FAIL' for c in result['checks']))

    def test_missing_decoded_file_fails_and_preserves_other_results(self):
        (self.folder() / 'gray127-decoded.json').unlink()
        result = self.readback()
        self.assertEqual(result['decoded_lists'], 15)
        self.assertEqual(result['sections']['evidence_validity'], 'FAIL')
        self.assertEqual(result['sections']['coverage'], 'FAIL')

    def test_missing_raw_file_fails(self):
        (self.folder() / 'gray127-output-0.f32').unlink()
        self.readback()

    def test_wrong_failure_stage_does_not_match_deletion_target(self):
        self.change_report(lambda r: r.update({'earliest_failing_stage': 'asset_identity'}), 'task', 'label_deletion')
        result = self.readback()
        self.assertEqual(result['sections']['historical_outcomes'], 'FAIL')

    def test_task_cause_requires_complete_wording_and_exception_type(self):
        full = 'Error occurred when initializing ImageClassifier: Got 1000 class(es) for output index 0, expected 999 according to the label map.'
        cases = [('java.lang.IllegalArgumentException', full.split(': ', 1)[1]),
                 ('java.lang.IllegalArgumentException', full.replace('1000 class', '1001 class')),
                 ('java.lang.IllegalArgumentException', 'unrelated prefix: ' + full),
                 ('java.lang.IllegalArgumentException', full + ' trailing text'),
                 ('java.lang.RuntimeException', full)]
        for exception, message in cases:
            with self.subTest(exception=exception, message=message):
                self.change_report(lambda r: r.update({'cause_chain': [{'type': exception, 'message': message}]}),
                                   'task', 'label_deletion')
                controllers = self.p2 / 'execution-results.json'
                rows = json.loads(controllers.read_text())
                row = next(r for r in rows if (r['consumer'], r['variant']) == ('task', 'label_deletion'))
                row['failures'] = [row['observed']]
                self.write(controllers, rows)
                result = self.module.Reader(self.root).run()
                check = next(c for c in result['checks'] if c['name'] == 'task/label_deletion: wrapped cardinality rejection')
                self.assertEqual(check['status'], 'FAIL')
                self.assertEqual(result['sections']['evidence_validity'], 'PASS')
                self.assertEqual(result['sections']['coverage'], 'PASS')

    def test_failed_build_and_wrong_apk_digest_cannot_pass_with_retained_outputs(self):
        path = self.p2 / 'build-results.json'
        original = json.loads(path.read_text())
        for field, value in [('package_status', 'FAIL'), ('apk_sha256', '0' * 64),
                             ('apk_model_sha256', '0' * 64), ('stages', {})]:
            with self.subTest(field=field):
                rows = json.loads(json.dumps(original))
                rows[0][field] = value
                self.write(path, rows)
                controllers = json.loads((self.p2 / 'execution-results.json').read_text())
                controllers[0]['build'] = rows[0]
                self.write(self.p2 / 'execution-results.json', controllers)
                self.freeze()
                result = self.module.Reader(self.root).run()
                self.assertEqual(result['sections']['evidence_validity'], 'FAIL')
                self.assertEqual(result['status'], 'FAIL')

    def test_missing_or_failed_install_and_wrong_target_are_rejected(self):
        path = self.folder().parent / 'logs/install.command.json'
        original = json.loads(path.read_text())
        for change in ('failed', 'wrong_target', 'missing'):
            with self.subTest(change=change):
                value = json.loads(json.dumps(original))
                if change == 'failed':
                    value['exit_code'] = 1
                if change == 'wrong_target':
                    value['command'][-1] = '/elsewhere/consumer.apk'
                self.write(path, value)
                if change == 'missing':
                    path.unlink()
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_completion_streams_required_for_every_configuration_including_deletion(self):
        self.shared_fixture(guarded=True)
        for consumer in self.module.CONSUMERS:
            logs = self.folder(consumer, 'label_deletion').parent / 'logs'
            (logs / 'install.stdout').write_bytes(
                b'Serving...\nPerforming Incremental Install\nSuccess\nInstall command complete in 3414 ms\n')
            (logs / 'install.stderr').write_bytes(b'All files should be loaded. Notifying the device.\n')
        (self.folder().parent / 'logs/install.stdout').write_bytes(b'Performing Streamed Install\r\nSuccess\r\n')
        result = self.readback('PASS')
        for consumer in self.module.CONSUMERS:
            for variant in self.module.VARIANTS:
                logs = self.folder(consumer, variant).parent / 'logs'
                for stage in ('install', 'clear_previous_evidence', 'instrumentation'):
                    for suffix in ('command.json', 'stdout', 'stderr'):
                        path = logs / (stage + '.' + suffix)
                        self.assertEqual(result['read_file_sha256'][str(path)], digest(path.read_bytes()))
        self.assertEqual(result['observed_input_records'], 18)
        self.assertEqual(result['decoded_lists'], 16)

    def test_zero_transport_exit_cannot_mask_failed_or_missing_completion(self):
        # Keep controller, tar, and device return bytes intact, including the
        # caught exceptions on deletion. One broken stream per configuration.
        errors = [
            ('install.stdout', b'Failure [INSTALL_FAILED]\nSuccess\n'),
            ('install.stdout', b'Not a Success\n'),
            ('install.stderr', b'adb: failed to install\n'),
            ('clear_previous_evidence.stdout', b'rm: failed\n'),
            ('clear_previous_evidence.stderr', b'Permission denied\n'),
            ('instrumentation.stdout', b'INSTRUMENTATION_CODE: -1\nINSTRUMENTATION_CODE: 0\n'),
            ('instrumentation.stdout', b'INSTRUMENTATION_RESULT: shortMsg=Process crashed.\nINSTRUMENTATION_CODE: 0\n'),
            ('instrumentation.stderr', b'INSTRUMENTATION_FAILED\n'),
            ('instrumentation.stdout', None),
            ('install.stdout', None),
        ]
        failed = set()
        units = [(c, v) for c in self.module.CONSUMERS for v in self.module.VARIANTS]
        for (consumer, variant), (filename, content) in zip(units, errors, strict=True):
            path = self.folder(consumer, variant).parent / 'logs' / filename
            if content is None:
                path.unlink()
            else:
                path.write_bytes(content)
            failed.add(f'{consumer}/{variant}: {path.stem} completion output')
        result = self.readback()
        self.assertEqual(result['sections'], {'evidence_validity': 'FAIL', 'coverage': 'PASS',
                                               'historical_outcomes': 'PASS'})
        self.assertEqual({c['name'] for c in result['checks'] if c['status'] == 'FAIL'}, failed)

    def test_completion_rejects_conflicts_and_wrong_evidence_target(self):
        logs = self.folder().parent / 'logs'
        normal = (logs / 'instrumentation.stdout').read_bytes()
        for output in (normal.replace(b'CODE: 0', b'CODE: -1'), normal + b'INSTRUMENTATION_CODE: 0\n',
                       normal.replace(b'result.json', b'other.json'), normal + b'Failed\n', b''):
            with self.subTest(output=output), self.assertRaises(ValueError):
                self.module.require_completion('instrumentation', output, b'')
        with self.assertRaises(ValueError):
            self.module.require_completion('unknown', b'', b'')

    def test_cleanup_must_target_installed_consumer_between_install_and_instrumentation(self):
        self.shared_fixture()
        path = self.folder('task', 'label_deletion').parent / 'logs/clear_previous_evidence.command.json'
        original = json.loads(path.read_text())
        other = self.folder('wrapper', 'label_deletion').parent / 'logs' / path.name
        command = original['command']
        for changes in ({'exit_code': 1}, {'exit_code': False}, {'timeout_seconds': 120}, {'cwd': '/other'},
                        {'command': json.loads(other.read_text())['command']},
                        {'command': [*command[:-1], 'files/other']},
                        {'command': [*command[:2], 'emulator-5556', *command[3:]]},
                        {'started_utc': '2026-12-15T00:00:05.09+00:00'},
                        {'started_utc': '2026-12-15T00:00:05.21+00:00'}, None):
            with self.subTest(changes=changes):
                if changes is None:
                    path.unlink()
                else:
                    self.write(path, {**original, **changes})
                result = self.module.Reader(self.root).run()
                self.assertEqual(result['sections']['evidence_validity'], 'FAIL')
                self.assertEqual(result['status'], 'FAIL')

    def test_controller_identity_build_observation_and_failure_are_required(self):
        path = self.p2 / 'execution-results.json'
        original = json.loads(path.read_text())
        for change in ('duplicate', 'build', 'observed', 'stages', 'harness_exception', 'instrumentation_exit_code'):
            with self.subTest(change=change):
                rows = json.loads(json.dumps(original))
                if change == 'duplicate':
                    rows[-1] = rows[0]
                else:
                    rows[0][change] = 1 if change == 'instrumentation_exit_code' else 'inconsistent'
                self.write(path, rows)
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')
        path.unlink()
        self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_instrumentation_failure_or_wrong_consumer_is_rejected(self):
        path = self.folder().parent / 'logs/instrumentation.command.json'
        original = json.loads(path.read_text())
        for change in ('exit_code', 'consumer', 'serial'):
            with self.subTest(change=change):
                value = json.loads(json.dumps(original))
                if change == 'exit_code':
                    value['exit_code'] = 1
                elif change == 'consumer':
                    value['command'][-1] = 'unrelated/Instrumentation'
                else:
                    value['command'][2] = 'emulator-5556'
                self.write(path, value)
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_reordered_controller_and_build_records_retain_relocated_path_support(self):
        for name in ('execution-results.json', 'build-results.json'):
            path = self.p2 / name
            self.write(path, list(reversed(json.loads(path.read_text()))))
        self.freeze()
        self.readback('PASS')

    def test_task_deletion_cannot_claim_later_classify_success(self):
        self.change_report(lambda r: r.update({'classify_inference_and_decoding_status': 'PASS'}), 'task', 'label_deletion')
        self.readback()

    def test_failed_preparation_is_not_hidden_by_valid_output(self):
        self.change_report(lambda r: r['observations'][0].update({'input_preparation_status': 'FAIL'}))
        self.readback()

    def test_missing_required_stage_key_reports_failure(self):
        self.change_report(lambda r: r['observations'][0].pop('inference_status'))
        result = self.readback()
        self.assertEqual(result['sections']['evidence_validity'], 'FAIL')

    def test_wrong_cross_consumer_score_is_detected(self):
        path = self.folder('task', 'original') / 'gray127-decoded.json'
        data = json.loads(path.read_text())
        data[0]['categories'][0].update({'score': 0.5, 'score_float_bits': struct.unpack('<I', struct.pack('<f', 0.5))[0]})
        self.write(path, data)
        result = self.readback()
        self.assertTrue(any(c['bitwise_differing_returned_scores'] == 1 for c in result['cross_consumer_returned_score_comparisons']))

    def test_duplicate_category_indices_fail(self):
        path = self.folder('task') / 'gray127-decoded.json'
        data = json.loads(path.read_text())
        data[0]['categories'][1]['category_index_field'] = data[0]['categories'][0]['category_index_field']
        self.write(path, data)
        self.readback()

    def shared_fixture(self, guarded=False):
        (self.p2 / 'scripts/start_emulator.py').unlink()
        (self.scratch / 'PROTOCOL.md').write_text('shared device')
        protocol = digest((self.scratch / 'PROTOCOL.md').read_bytes())
        files = {}
        scripts = ['android/scripts/start_emulator.py', 'android/scripts/check_android_ready.py',
                   'round/P2/scripts/run.py']
        if guarded:
            scripts.extend(['round/P2/scripts/adb_completion.py', 'round/P2/scripts/generation_check.py'])
            (self.p2 / 'scripts/run.py').write_text('from adb_completion import require_completion\n')
            (self.p2 / 'scripts/prepare.py').write_text('import generation_check\n')
        for name in scripts:
            path = self.scratch / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.is_file():
                path.write_text('# synthetic Android source\n')
            files[name] = digest(path.read_bytes())

        def stamp(t):
            return f'2026-12-15T00:00:0{t}+00:00'

        self.write(self.scratch / 'provenance/pre-execution-source-freeze.json',
                   dict(model_execution_started=False, source_files=files,
                        created_utc=stamp(0), protocol_sha256=protocol))
        self.write(self.p2 / 'PLAN_FREEZE.json', dict(new_run=True, created_utc=stamp(0),
                                                     protocol_sha256=protocol))
        self.freeze()
        freeze = self.p2 / 'EXECUTION_INPUT_FREEZE.json'
        self.write(freeze, dict(json.loads(freeze.read_text()), status='before_first_model_execution',
                                utc=stamp(2)))
        self.write(self.p2 / 'prerequisites/functional-readiness.json',
                   dict(status='PASS', serial='emulator-5554', observations=[dict(stable_observations=3)]))
        for i, (stage, args) in enumerate([
                ('android-boot', ['/original/android/scripts/start_emulator.py']),
                ('p2-readiness', ['/original/android/scripts/check_android_ready.py',
                                  '--adb', '/original/android/sdk/platform-tools/adb', '--serial',
                                  'emulator-5554', '--evidence',
                                  '/original/round/P2/prerequisites/functional-readiness.json', '--timeout', '90']),
                ('p2-primary', ['/original/round/P2/scripts/run.py'])]):
            self.write(self.scratch / 'stages' / stage / 'command.json',
                       dict(status='COMPLETED', cwd='/original', exit_code=0, command=['python3', *args],
                            started_utc=stamp(2*i+1), completed_utc=stamp(2*i+2)))

    def test_shared_launcher_is_covered_by_prior_source_freeze(self):
        self.shared_fixture()
        self.readback('PASS')

    def test_standalone_collector_import_requires_helper_even_if_file_and_freeze_entry_vanish(self):
        (self.p2 / 'scripts/run.py').write_text('import adb_completion as guard\n')
        (self.p2 / 'scripts/build.py').write_text('from generation_check import validate\n')
        self.freeze()
        result = self.readback()
        check = next(c for c in result['checks'] if c['name'].startswith('freeze covers'))
        self.assertEqual(check['missing'], ['scripts/adb_completion.py', 'scripts/generation_check.py'])

    def test_shared_guard_must_also_match_prior_source_freeze(self):
        self.shared_fixture(guarded=True)
        path = self.scratch / 'provenance/pre-execution-source-freeze.json'
        source = json.loads(path.read_text())
        for name in ('adb_completion.py', 'generation_check.py'):
            with self.subTest(name=name):
                files = source['source_files'].copy()
                del files['round/P2/scripts/' + name]
                self.write(path, {**source, 'source_files': files})
                result = self.module.Reader(self.root).run()
                self.assertEqual(result['sections']['coverage'], 'FAIL')

    def test_malformed_frozen_collector_is_reported_without_executing_it(self):
        (self.p2 / 'scripts/run.py').write_text('from adb_completion import (\n')
        self.freeze()
        result = self.readback()
        self.assertEqual(result['sections']['evidence_validity'], 'FAIL')

    def test_unit_commands_must_follow_freeze_and_stay_inside_execution_window(self):
        self.shared_fixture()
        path = self.folder().parent / 'logs/instrumentation.command.json'
        original = json.loads(path.read_text())
        for instant in ('2026-12-14T00:00:00+00:00', '2026-12-15T00:00:07+00:00',
                        '2026-12-15T00:00:05.2', None):
            with self.subTest(instant=instant):
                self.write(path, {**original, 'started_utc': instant})
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_collection_identity_status_and_timeout_are_required(self):
        path = self.folder().parent / 'logs/evidence-tar.command.json'
        original = json.loads(path.read_text())
        for changes in ({'exit_code': 9}, {'timeout': True}, {'command': ['/bin/true']},
                        {'cwd': '/different'}, {'timeout_seconds': 90}):
            with self.subTest(changes=changes):
                self.write(path, {**original, **changes})
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_empty_malformed_missing_or_wrong_collection_cannot_reuse_device_results(self):
        path = self.folder().parent / 'logs/evidence-tar.stdout'
        other = self.folder('task', 'original').parent / 'logs/evidence-tar.stdout'
        for content in (b'', b'not a tar', other.read_bytes(), None):
            with self.subTest(content=None if content is None else len(content)):
                if content is None:
                    path.unlink()
                else:
                    path.write_bytes(content)
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_missing_standalone_launcher_without_shared_freeze_still_fails(self):
        (self.p2 / 'scripts/start_emulator.py').unlink()
        self.freeze()
        self.readback()

    def test_shared_launcher_drift_fails(self):
        self.shared_fixture()
        (self.scratch / 'android/scripts/start_emulator.py').write_text('changed')
        self.readback()

    def test_shared_probe_wrong_device_or_time_fails(self):
        self.shared_fixture()
        path = self.scratch / 'stages/p2-readiness/command.json'
        original = path.read_text()
        for before, after in [('emulator-5554', 'emulator-5556'), ('00:00:04', '00:00:08')]:
            with self.subTest(before=before):
                path.write_text(original.replace(before, after))
                self.assertEqual(self.module.Reader(self.root).run()['status'], 'FAIL')

    def test_empty_freeze_does_not_pass(self):
        self.write(self.p2 / 'EXECUTION_INPUT_FREEZE.json', {'utc': '2026-12-15T00:00:00+00:00', 'files': []})
        result = self.readback()
        self.assertEqual(result['sections']['coverage'], 'FAIL')

    def test_apks_and_build_index_alone_do_not_establish_freeze_coverage(self):
        path = self.p2 / 'EXECUTION_INPUT_FREEZE.json'
        data = json.loads(path.read_text())
        data['files'] = [row for row in data['files'] if row['path'] == 'build-results.json' or row['path'].endswith('.apk')]
        self.write(path, data)
        result = self.readback()
        check = next(c for c in result['checks'] if c['name'].startswith('freeze covers'))
        self.assertIn('EXPERIMENT_P2_PLAN.md', check['missing'])
        self.assertIn('scripts/ContractInstrumentation.java', check['missing'])
        self.assertEqual(result['sections']['coverage'], 'FAIL')

    def test_new_script_also_requires_a_freeze_entry(self):
        (self.p2 / 'scripts/new_adapter.py').write_text('# synthetic new copied source\n')
        result = self.readback()
        check = next(c for c in result['checks'] if c['name'].startswith('freeze covers'))
        self.assertEqual(check['missing'], ['scripts/new_adapter.py'])

    def test_unfrozen_postprocessing_tools_can_be_added_after_execution(self):
        for name in self.module.POSTPROCESSING_SCRIPTS:
            (self.p2 / 'scripts' / name).write_text('# synthetic later postprocessing\n')
        self.readback('PASS')

    def test_explicitly_frozen_postprocessor_bytes_are_still_checked(self):
        path = self.p2 / 'scripts/normalize_results.py'
        path.write_text('# synthetic frozen postprocessing\n')
        self.freeze()
        path.write_text('# changed frozen bytes\n')
        result = self.readback()
        self.assertEqual(result['sections']['evidence_validity'], 'FAIL')

    def test_duplicate_build_identity_does_not_pass(self):
        path = self.p2 / 'build-results.json'
        data = json.loads(path.read_text())
        data[1] = dict(data[0])
        self.write(path, data)
        self.freeze()
        self.readback()

    def test_duplicate_model_identity_does_not_pass(self):
        path = self.root / 'INPUTS.json'
        data = json.loads(path.read_text())
        data['input_models'][1] = dict(data['input_models'][0])
        self.write(path, data)
        self.readback()

    def test_cli_returns_failure_for_malformed_json(self):
        (self.folder() / 'result.json').write_text('{')
        with contextlib.redirect_stdout(io.StringIO()):
            code = self.module.main(['--round-root', str(self.root), '--output', str(self.scratch / 'review.json')])
        self.assertEqual(code, 1)

    def test_nonfinite_json_number_is_reported_as_invalid_evidence(self):
        self.change_report(lambda r: r.update({'untrusted_extra_field': float('nan')}))
        result = self.readback()
        self.assertEqual(result['sections']['evidence_validity'], 'FAIL')

    def test_output_cannot_replace_a_review_or_write_into_evidence(self):
        output = self.scratch / 'existing.json'
        output.write_text('preserved')
        with self.assertRaises(FileExistsError):
            self.module.verify(self.root, output)
        self.assertEqual(output.read_text(), 'preserved')
        with self.assertRaises(ValueError):
            self.module.verify(self.root, self.root / 'review.json')
        self.assertFalse((self.root / 'review.json').exists())
        with self.assertRaises(ValueError):
            self.module.verify(self.root, SCRIPT.parent / 'not-created.json')


if __name__ == '__main__':
    unittest.main()
