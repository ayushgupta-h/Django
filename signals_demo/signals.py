import threading
import time

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from signals_demo.models import DemoItem, SignalLog

signal_trace = {
    'events': [],
    'handler_started_at': None,
    'handler_finished_at': None,
    'thread_id': None,
    'thread_name': None,
    'in_atomic_block': None,
}


def reset_trace():
    signal_trace['events'] = []
    signal_trace['handler_started_at'] = None
    signal_trace['handler_finished_at'] = None
    signal_trace['thread_id'] = None
    signal_trace['thread_name'] = None
    signal_trace['in_atomic_block'] = None


@receiver(post_save, sender=DemoItem)
def on_demo_item_saved(sender, instance, created, **kwargs):
    if not created:
        return

    if instance.mode == 'sync':
        signal_trace['events'].append('signal_started')
        signal_trace['handler_started_at'] = time.perf_counter()
        time.sleep(2)
        signal_trace['handler_finished_at'] = time.perf_counter()
        signal_trace['events'].append('signal_finished')
        return

    if instance.mode == 'thread':
        current = threading.current_thread()
        signal_trace['thread_id'] = current.ident
        signal_trace['thread_name'] = current.name
        return

    if instance.mode == 'transaction':
        signal_trace['in_atomic_block'] = connection.in_atomic_block
        SignalLog.objects.create(
            item_name=instance.name,
            note='Written inside post_save signal handler',
        )
