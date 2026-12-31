package Recomp.PrdnID.Game;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

import org.json.JSONObject;

// 0.2.8: pengumuman bebas di banner layar awal (mis. "Ada voting game di Telegram"). Isinya dibaca dari file
// `notice.json` di root repo GitHub rilis (alamat repo sama dengan UpdateChecker), jadi teks, teks tombol, dan
// tautannya bisa diganti kapan saja lewat edit file itu di GitHub, tanpa build ulang dan tanpa rilis baru.
// Dibaca di thread terpisah tiap peluncuran; gagal/kosong/aktif=false = tidak ada pengumuman (banner update jalan seperti biasa).
final class NoticeChecker {
    private static final int TIMEOUT_MS = 8000;

    static final class Notice {
        String id;      // bebas; ganti bila pengumuman baru
        String title;   // baris atas banner
        String text;    // baris bawah banner (boleh kosong, boleh banyak baris dengan \n)
        String button;  // tulisan tombol
        String url;     // tujuan tombol UNDUH (https saja); boleh kosong
        String version = "", telegram = "", github = "", support = "";
        boolean active;  // kartu tampil; link tombol bawah tetap dipakai walau false
        final java.util.List<String> changes = new java.util.ArrayList<>();
    }

    interface Listener {
        // pengumuman aktif atau null; dijalankan di main thread
        void onResult(Notice notice);
    }

    private NoticeChecker() {}

    static void check(Context context, Listener listener) {
        final String repo = context.getApplicationContext().getString(R.string.github_repo).trim();
        if (repo.isEmpty()) return;  // build lokal: tidak menanyakan apa pun
        String v = "";
        try {
            v = context.getPackageManager().getPackageInfo(context.getPackageName(), 0).versionName;
        } catch (Exception e) {
            // tidak diketahui: dianggap sudah terbaru
        }
        final String installed = v;
        Handler main = new Handler(Looper.getMainLooper());
        new Thread(() -> {
            Notice n = null;
            try {
                n = fetch(repo, installed);
            } catch (Exception e) {
                // offline atau file belum ada: tidak ada pengumuman
            }
            Notice found = n;
            if (found != null) main.post(() -> listener.onResult(found));
        }, "NoticeCheck").start();
    }

    private static Notice fetch(String repo, String installed) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL("https://raw.githubusercontent.com/" + repo + "/HEAD/notifikasi.js").openConnection();
        c.setConnectTimeout(TIMEOUT_MS);
        c.setReadTimeout(TIMEOUT_MS);
        c.setRequestProperty("User-Agent", "XboxRecomp-Android");
        try {
            if (c.getResponseCode() != 200) return null;  // 404: belum ada file
            // notifikasi.js: baris komentar // dibuang, lalu yang dibaca hanya objek { ... }
            String s = read(c.getInputStream()).replaceAll("(?m)^\\s*//.*$", "")
                    // koma yang terlupa di antara dua baris "..." ditambahkan, supaya satu salah ketik tidak mematikan semuanya
                    .replaceAll("\"[ \\t]*(\\r?\\n\\s*\")", "\",$1");
            int from = s.indexOf('{'), to = s.lastIndexOf('}');
            if (from < 0 || to < from) return null;
            JSONObject j = new JSONObject(s.substring(from, to + 1));
            Notice n = new Notice();
            // "update" bila versi terpasang di bawah update.versi, selain itu "umum"
            JSONObject up = j.optJSONObject("update"), link = j.optJSONObject("link");
            boolean old = up != null && up.optBoolean("aktif", true) && lower(installed, up.optString("versi", ""));
            JSONObject box = old ? up : j.optJSONObject("umum");
            if (box == null) box = new JSONObject();
            n.active = box.length() > 0 && box.optBoolean("aktif", true);
            n.title = clip(box.optString("judul", old ? "UPDATE BARU" : "INFO"), 30);
            n.version = old ? clip(up.optString("versi", ""), 12) : "";
            n.id = old ? "update " + n.version : "umum " + n.title;
            org.json.JSONArray list = box.optJSONArray(old ? "changelog" : "isi");
            for (int i = 0; list != null && i < list.length() && i < 30; i++) n.changes.add(clip(list.optString(i), 90));
            n.text = n.changes.isEmpty() ? "" : "\u2022 " + String.join("\n\u2022 ", n.changes);
            n.url = web(box.optString("tautan", ""));
            n.button = clip(box.optString("tombol", ""), 16);
            if (n.button.isEmpty()) n.button = old ? "UNDUH" : "BUKA";
            if (link != null) {
                n.github = web(link.optString("github", ""));
                n.telegram = web(link.optString("telegram", ""));
                n.support = web(link.optString("support", ""));
            }
            return n;
        } finally {
            c.disconnect();
        }
    }

    // true bila a lebih lama dari b, dibandingkan angka per angka (0.9.0 < 0.10.0)
    private static boolean lower(String a, String b) {
        if (a == null || a.isEmpty() || b.trim().isEmpty()) return false;
        String[] x = a.split("\\."), y = b.trim().replaceFirst("^v", "").split("\\.");
        for (int i = 0; i < Math.max(x.length, y.length); i++) {
            int p = number(x, i), q = number(y, i);
            if (p != q) return p < q;
        }
        return false;
    }

    private static int number(String[] parts, int i) {
        if (i >= parts.length) return 0;
        String d = parts[i].replaceAll("[^0-9].*$", "");
        return d.isEmpty() || d.length() > 9 ? 0 : Integer.parseInt(d);
    }

    // hanya tautan web, bukan intent:, file:, dst.
    private static String web(String url) {
        url = url.trim();
        return url.startsWith("https://") ? url : "";
    }

    private static String clip(String s, int max) {
        s = s.trim();
        return s.length() > max ? s.substring(0, max - 1).trim() + "…" : s;
    }

    private static String read(InputStream in) throws Exception {
        try (in) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int total = 0;
            for (int n; (n = in.read(buf)) > 0;) {
                out.write(buf, 0, n);
                if ((total += n) > 16384) throw new Exception("terlalu besar");
            }
            return out.toString(StandardCharsets.UTF_8.name());
        }
    }
}
