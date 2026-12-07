package com.example.intrudermonitor;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import com.bumptech.glide.Glide;
import com.bumptech.glide.load.engine.DiskCacheStrategy;
import com.bumptech.glide.load.model.GlideUrl;
import com.bumptech.glide.load.model.LazyHeaders;
import java.util.ArrayList;
import java.util.List;

public final class PostAdapter extends RecyclerView.Adapter<PostAdapter.Holder> {
    public interface OnOpen { void open(DetectionPost post); }
    private final List<DetectionPost> posts = new ArrayList<>();
    private final OnOpen onOpen;
    private String token = "";

    public PostAdapter(OnOpen onOpen) { this.onOpen = onOpen; }
    public void setToken(String token) { this.token = token == null ? "" : token; }
    public void setPosts(List<DetectionPost> items) {
        posts.clear();
        posts.addAll(items);
        notifyDataSetChanged();
    }
    @NonNull @Override public Holder onCreateViewHolder(@NonNull ViewGroup parent, int type) {
        return new Holder(LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_detection, parent, false));
    }
    @Override public void onBindViewHolder(@NonNull Holder h, int position) {
        DetectionPost post = posts.get(position);
        h.title.setText(post.categoryName());
        h.date.setText(post.displayedDate);
        h.subtitle.setText("Event #" + post.id);
        h.itemView.setOnClickListener(v -> onOpen.open(post));
        if (post.imageUrl.isEmpty()) {
            h.image.setImageResource(android.R.drawable.ic_menu_gallery);
        } else {
            Object source = token.isEmpty() ? post.imageUrl : new GlideUrl(post.imageUrl,
                    new LazyHeaders.Builder().addHeader("Authorization", "Token " + token).build());
            Glide.with(h.itemView).load(source)
                    .diskCacheStrategy(DiskCacheStrategy.NONE).skipMemoryCache(true)
                    .centerCrop().placeholder(android.R.drawable.ic_menu_gallery)
                    .error(android.R.drawable.ic_menu_report_image).into(h.image);
        }
    }
    @Override public int getItemCount() { return posts.size(); }
    static final class Holder extends RecyclerView.ViewHolder {
        final ImageView image;
        final TextView title, date, subtitle;
        Holder(View v) {
            super(v);
            image = v.findViewById(R.id.eventImage);
            title = v.findViewById(R.id.eventTitle);
            date = v.findViewById(R.id.eventDate);
            subtitle = v.findViewById(R.id.eventSubtitle);
        }
    }
}
