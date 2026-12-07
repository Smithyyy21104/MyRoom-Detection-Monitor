package com.example.intrudermonitor;

import org.json.JSONObject;
import java.net.URL;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

public final class DetectionPost {
    public final int id;
    public final String title;
    public final String description;
    public final String dateIso;
    public final String displayedDate;
    public final String localDay;
    public final String imageUrl;
    public final String category;

    public DetectionPost(int id, String title, String description, String dateIso, String imageUrl) {
        this.id = id;
        this.title = title;
        this.description = description;
        this.dateIso = dateIso;
        this.imageUrl = imageUrl;
        this.category = classify(title, description);
        String label = dateIso;
        String day = dateIso.length() >= 10 ? dateIso.substring(0, 10) : dateIso;
        try {
            OffsetDateTime parsed = OffsetDateTime.parse(dateIso);
            var local = parsed.atZoneSameInstant(ZoneId.systemDefault());
            label = local.format(DateTimeFormatter.ofPattern("MMM d, yyyy · h:mm a", Locale.getDefault()));
            day = local.toLocalDate().toString();
        } catch (Exception ignored) {
            // An unparseable server date is displayed as provided, not fabricated.
        }
        this.displayedDate = label;
        this.localDay = day;
    }

    public static DetectionPost fromJson(JSONObject obj, String base) throws Exception {
        String image = obj.optString("image_url", "");
        if (image.isEmpty() || image.equals("null")) image = obj.optString("image", "");
        String absolute = "";
        if (!image.isEmpty() && !image.equals("null")) {
            URL server = new URL(base + "/");
            URL candidate = new URL(server, image);
            // Older Django serializers may return absolute 127.0.0.1 image URLs.
            // Keep image requests on the user-configured, authenticated host.
            absolute = new URL(server, candidate.getFile()).toString();
        }
        String date = obj.optString("occurred_at", "");
        if (date.isEmpty() || date.equals("null")) date = obj.optString("created_date", "");
        String classes = obj.optString("detected_classes", "");
        String description = classes.isEmpty() || classes.equals("null")
                ? obj.optString("text", "") : classes;
        return new DetectionPost(obj.optInt("id", -1), obj.optString("title", "Event"),
                description, date, absolute);
    }

    static String classify(String title, String description) {
        String text = (title + " " + description).toLowerCase(Locale.ROOT);
        if (text.contains("person")) return "person";
        String[] animals = {"cat", "dog", "bird", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe"};
        for (String animal : animals) {
            if (text.contains(animal)) return "animal";
        }
        return "other";
    }

    public String categoryName() {
        if (category.equals("person")) return "Person";
        if (category.equals("animal")) return "Animal";
        return "Other object";
    }
}
