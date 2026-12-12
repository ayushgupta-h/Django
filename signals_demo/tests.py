import threading
import time

from django.db import transaction
from django.test import SimpleTestCase, TransactionTestCase

from signals_demo.models import DemoItem, SignalLog
from signals_demo.rectangle import Rectangle
from signals_demo.signals import reset_trace, signal_trace


class DjangoSignalsProofTests(TransactionTestCase):
    def test_q1_signal_runs_synchronously(self):
        reset_trace()

        signal_trace['events'].append('before_save')
        start = time.perf_counter()
        DemoItem.objects.create(name='sync-test', mode='sync')
        elapsed = time.perf_counter() - start
        signal_trace['events'].append('after_save')

        self.assertEqual(
            signal_trace['events'],
            ['before_save', 'signal_started', 'signal_finished', 'after_save'],
        )
        self.assertGreaterEqual(elapsed, 1.9)

    def test_q2_signal_runs_in_same_thread(self):
        reset_trace()

        caller = threading.current_thread()
        DemoItem.objects.create(name='thread-test', mode='thread')

        self.assertEqual(signal_trace['thread_id'], caller.ident)
        self.assertEqual(signal_trace['thread_name'], caller.name)

    def test_q3_signal_runs_in_same_database_transaction(self):
        reset_trace()
        item_name = 'tx-rollback-test'
        log_seen_inside_atomic = False

        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                DemoItem.objects.create(name=item_name, mode='transaction')
                log_seen_inside_atomic = SignalLog.objects.filter(
                    item_name=item_name
                ).exists()
                raise RuntimeError('Force transaction rollback')

        self.assertTrue(signal_trace['in_atomic_block'])
        self.assertTrue(log_seen_inside_atomic)
        self.assertFalse(DemoItem.objects.filter(name=item_name).exists())
        self.assertFalse(SignalLog.objects.filter(item_name=item_name).exists())


class RectangleClassTests(SimpleTestCase):
    def test_iterates_length_then_width_in_expected_dict_format(self):
        rect = Rectangle(10, 5)
        self.assertEqual(list(rect), [{'length': 10}, {'width': 5}])
        # Confirm repeated iteration works on the same instance.
        self.assertEqual(list(rect), [{'length': 10}, {'width': 5}])

    def test_requires_integer_dimensions(self):
        with self.assertRaises(TypeError):
            Rectangle('10', 5)
        with self.assertRaises(TypeError):
            Rectangle(10, 5.5)
        with self.assertRaises(TypeError):
            Rectangle(True, 5)
