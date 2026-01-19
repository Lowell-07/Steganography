from django.core.management.base import BaseCommand
from SteganoSpeech.utils import cleanup_old_files

class Command(BaseCommand):
    help = 'Deletes temporary media files older than 24 hours'

    def add_arguments(self, parser):
        parser.add_argument(
            '--hours',
            type=int,
            default=24,
            help='Age in hours of files to delete (default: 24)',
        )

    def handle(self, *args, **options):
        hours = options['hours']
        self.stdout.write(f"Cleaning up files older than {hours} hours...")
        cleanup_old_files(hours=hours)
        self.stdout.write(self.style.SUCCESS('Cleanup operation completed.'))
