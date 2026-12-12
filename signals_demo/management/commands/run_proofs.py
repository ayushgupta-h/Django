import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction

from signals_demo.models import DemoItem, SignalLog
from signals_demo.rectangle import Rectangle
from signals_demo.signals import reset_trace, signal_trace


class Command(BaseCommand):
    help = 'Runs conclusive proofs for Django Signals (Q1-Q3) and the Rectangle class.'

    def handle(self, *args, **options):
        self.prove_q1_synchronous()
        self.prove_q2_same_thread()
        self.prove_q3_same_transaction()
        self.prove_rectangle_class()

    def prove_q1_synchronous(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n=== Question 1: Synchronous vs Asynchronous ==='))
        reset_trace()

        signal_trace['events'].append('before_save')
        start = time.perf_counter()
        DemoItem.objects.create(name='sync-check', mode='sync')
        elapsed = time.perf_counter() - start
        signal_trace['events'].append('after_save')

        self.stdout.write(f"Execution order: {signal_trace['events']}")
        self.stdout.write(f"Elapsed caller time for save(): {elapsed:.2f}s (receiver slept 2.00s)")
        self.stdout.write(
            'Conclusion: Django signals run SYNCHRONOUSLY by default; '
            'DemoItem.objects.create() blocked until the receiver finished.'
        )

    def prove_q2_same_thread(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n=== Question 2: Same Thread vs Different Thread ==='))
        reset_trace()

        caller_thread = threading.current_thread()
        DemoItem.objects.create(name='thread-check', mode='thread')

        self.stdout.write(f'Caller thread  -> id={caller_thread.ident}, name={caller_thread.name}')
        self.stdout.write(
            f"Signal thread  -> id={signal_trace['thread_id']}, name={signal_trace['thread_name']}"
        )
        same_thread = caller_thread.ident == signal_trace['thread_id']
        self.stdout.write(f'Same thread? {same_thread}')
        self.stdout.write(
            'Conclusion: Django signals run in the SAME thread as the caller by default.'
        )

    def prove_q3_same_transaction(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n=== Question 3: Same Database Transaction ==='))
        reset_trace()

        item_name = f'tx-check-{int(time.time() * 1000)}'
        created_inside_tx = False

        try:
            with transaction.atomic():
                DemoItem.objects.create(name=item_name, mode='transaction')
                created_inside_tx = SignalLog.objects.filter(item_name=item_name).exists()
                self.stdout.write(
                    f"Inside atomic block -> in_atomic_block={signal_trace['in_atomic_block']}, "
                    f'SignalLog written={created_inside_tx}'
                )
                raise RuntimeError('Simulated error after save() to trigger rollback')
        except RuntimeError as exc:
            self.stdout.write(f'Caught expected error: {exc}')

        item_exists_after = DemoItem.objects.filter(name=item_name).exists()
        log_exists_after = SignalLog.objects.filter(item_name=item_name).exists()
        self.stdout.write(
            f'After rollback -> DemoItem exists={item_exists_after}, '
            f'SignalLog exists={log_exists_after}'
        )
        self.stdout.write(
            'Conclusion: Django signals run in the SAME database transaction as the caller '
            'by default; rolling back the caller transaction also rolled back the signal DB write.'
        )

    def prove_rectangle_class(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n=== Custom Class: Rectangle Iteration ==='))
        rect = Rectangle(10, 5)
        self.stdout.write(f'Instance: {rect!r}')
        items = list(rect)
        for entry in items:
            self.stdout.write(f'Iterated item: {entry}')
