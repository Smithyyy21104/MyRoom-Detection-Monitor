class ChangeDetector:
    """Ch08 baseline: new event only on an object *class* 0 -> 1 transition."""

    def __init__(self, monitored_classes=None):
        self.previous = set()
        self.monitored = set(monitored_classes) if monitored_classes else None

    def update(self, detected_classes):
        current = set(detected_classes)
        if self.monitored is not None:
            current &= self.monitored
        new = current - self.previous
        self.previous = current
        return sorted(new)
