from django.http import JsonResponse
from signals_demo.rectangle import Rectangle


def index(request):
    rect = Rectangle(10, 5)
    return JsonResponse(
        {
            'project': 'Djanga',
            'description': 'Django Signals proofs and iterable Rectangle class.',
            'commands': {
                'run_proofs': 'python manage.py run_proofs',
                'run_tests': 'python manage.py test',
            },
            'rectangle_sample': list(rect),
        }
    )
