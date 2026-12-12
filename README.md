# Djanga — Django Signals & Custom Python Class

A self-contained Django project answering the Django Signals questions (with runnable, verifiable proofs) and implementing the iterable `Rectangle` class.

---

## Topic 1: Django Signals

### Question 1: By default, are Django signals executed synchronously or asynchronously?

**Answer:** **Synchronously.**  
When a signal is emitted (for example `post_save.send(...)` inside `Model.save()`), Django calls each connected receiver directly in sequence and blocks until all receivers finish before returning control to the caller.

**Proof snippet (`signals_demo/signals.py` & `signals_demo/management/commands/run_proofs.py`):**

```python
# signals_demo/signals.py
@receiver(post_save, sender=DemoItem)
def on_demo_item_saved(sender, instance, created, **kwargs):
    if instance.mode == 'sync':
        signal_trace['events'].append('signal_started')
        time.sleep(2)
        signal_trace['events'].append('signal_finished')

# Caller
signal_trace['events'].append('before_save')
start = time.perf_counter()
DemoItem.objects.create(name='sync-check', mode='sync')
elapsed = time.perf_counter() - start
signal_trace['events'].append('after_save')
```

If signals ran asynchronously, `DemoItem.objects.create(...)` would return immediately and `'after_save'` would appear before `'signal_finished'`. Instead, `events` is `['before_save', 'signal_started', 'signal_finished', 'after_save']` and `elapsed` is ~2.0 seconds.

---

### Question 2: Do Django signals run in the same thread as the caller?

**Answer:** **Yes, by default they run in the same thread as the caller.**  
Because Django dispatches signal receivers synchronously in-process without spawning worker threads, `threading.current_thread()` inside the signal receiver has the exact same thread ID and name as the code that triggered `save()`.

**Proof snippet (`signals_demo/signals.py` & `signals_demo/management/commands/run_proofs.py`):**

```python
# signals_demo/signals.py
@receiver(post_save, sender=DemoItem)
def on_demo_item_saved(sender, instance, created, **kwargs):
    if instance.mode == 'thread':
        current = threading.current_thread()
        signal_trace['thread_id'] = current.ident
        signal_trace['thread_name'] = current.name

# Caller
caller_thread = threading.current_thread()
DemoItem.objects.create(name='thread-check', mode='thread')
assert caller_thread.ident == signal_trace['thread_id']
assert caller_thread.name == signal_trace['thread_name']
```

---

### Question 3: By default, do Django signals run in the same database transaction as the caller?

**Answer:** **Yes, by default they run in the same database transaction as the caller.**  
Any database operations performed inside a signal handler share the caller's active `transaction.atomic()` block. If an exception happens after `save()` and the caller's transaction rolls back, the database writes made by the signal receiver are rolled back too. (This is also why Django provides `transaction.on_commit()` when you only want side effects to run after a commit succeeds.)

**Proof snippet (`signals_demo/signals.py` & `signals_demo/management/commands/run_proofs.py`):**

```python
# signals_demo/signals.py
@receiver(post_save, sender=DemoItem)
def on_demo_item_saved(sender, instance, created, **kwargs):
    if instance.mode == 'transaction':
        signal_trace['in_atomic_block'] = connection.in_atomic_block
        SignalLog.objects.create(
            item_name=instance.name,
            note='Written inside post_save signal handler',
        )

# Caller
try:
    with transaction.atomic():
        DemoItem.objects.create(name='tx-check', mode='transaction')
        assert SignalLog.objects.filter(item_name='tx-check').exists() is True
        raise RuntimeError('Simulated error after save() to trigger rollback')
except RuntimeError:
    pass

# Both rows are gone because the signal ran in the same transaction
assert DemoItem.objects.filter(name='tx-check').exists() is False
assert SignalLog.objects.filter(item_name='tx-check').exists() is False
```

---

## Topic 2: Custom Classes in Python (`Rectangle`)

Implemented in [`signals_demo/rectangle.py`](signals_demo/rectangle.py):

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        if isinstance(length, bool) or not isinstance(length, int):
            raise TypeError('length must be an int')
        if isinstance(width, bool) or not isinstance(width, int):
            raise TypeError('width must be an int')

        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}
```

Example usage:

```python
rect = Rectangle(10, 5)
for item in rect:
    print(item)
# {'length': 10}
# {'width': 5}
```

---

## Project Structure

```text
Djanga/
├── djanga_project/
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── signals_demo/
│   ├── management/
│   │   └── commands/
│   │       └── run_proofs.py
│   ├── migrations/
│   ├── apps.py
│   ├── models.py
│   ├── rectangle.py
│   ├── signals.py
│   ├── tests.py
│   └── views.py
├── manage.py
├── README.md
└── requirements.txt
```

---

## Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/ayushgupta-h/Django.git
   cd Django
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux:
   # source .venv/bin/activate
   ```

3. **Install dependencies and apply migrations**
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   ```

4. **Run the conclusive proofs**
   ```bash
   python manage.py run_proofs
   ```

5. **Run the automated Django test suite**
   ```bash
   python manage.py test
   ```
