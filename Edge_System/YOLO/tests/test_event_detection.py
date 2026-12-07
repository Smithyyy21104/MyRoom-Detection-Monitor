import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from event_detection import ChangeDetector

class ChangeDetectorTests(unittest.TestCase):
    def test_new_person_appears_once(self):
        d = ChangeDetector(['person'])
        self.assertEqual(d.update([]), [])
        self.assertEqual(d.update(['person']), ['person'])
        self.assertEqual(d.update(['person']), [])

    def test_departure_reappearance_causes_a_second_event(self):
        d = ChangeDetector(['person'])
        self.assertEqual(d.update(['person']), ['person'])
        self.assertEqual(d.update([]), [])
        self.assertEqual(d.update(['person']), ['person'])

    def test_other_classes_are_ignored_when_monitoring_person(self):
        d = ChangeDetector(['person'])
        self.assertEqual(d.update(['dog', 'cat']), [])
        self.assertEqual(d.update(['dog', 'person']), ['person'])

    def test_two_persons_do_not_create_two_class_events(self):
        d = ChangeDetector(['person'])
        self.assertEqual(d.update(['person']), ['person'])
        self.assertEqual(d.update(['person', 'person']), [])

    def test_all_classes_mode(self):
        d = ChangeDetector()
        self.assertEqual(d.update(['dog', 'person']), ['dog', 'person'])
        self.assertEqual(d.update(['dog', 'cat']), ['cat'])

if __name__ == '__main__':
    unittest.main()
