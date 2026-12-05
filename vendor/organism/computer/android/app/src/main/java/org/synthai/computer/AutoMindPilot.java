package org.synthai.computer;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.LinkProperties;
import android.util.Log;

import java.io.File;
import java.io.IOException;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.Map;

/** Runs the packaged AutoMind process in Codex2's embedded PRoot runtime. */
final class AutoMindPilot {
    static final String ORIGIN = "http://127.0.0.1:8000";
    static final String ASSET = "web/runtime/automind-r16-arm64";
    private static Process process;

    static synchronized void start(Context context) throws Exception {
        if (process != null && process.isAlive()) return;
        if (!LinuxBridge.isArm64()) throw new IOException("The AutoMind pilot requires an ARM64 device.");
        long updated = context.getPackageManager().getPackageInfo(context.getPackageName(), 0).lastUpdateTime;
        File data = new File(context.getFilesDir(), "automind-data");
        LinuxBridge bridge = new LinuxBridge(context, data, "automind-r16-" + updated, ASSET);
        if (!bridge.ensurePrepared()) throw new IOException("The packaged AutoMind Linux runtime is missing.");
        File rootfs = bridge.rootfsDirectory();
        writeResolver(context, rootfs);
        ProcessBuilder command = new ProcessBuilder(
                bridge.prootBinary().getAbsolutePath(), "-0", "-r", rootfs.getAbsolutePath(),
                "-b", data.getAbsolutePath() + ":/data",
                "-b", context.getCacheDir().getAbsolutePath() + ":/tmp",
                "-b", "/dev", "-b", "/proc",
                "-w", "/opt/automind", "/bin/bash", "/opt/automind/start-backend.sh");
        Map<String, String> env = command.environment();
        env.put("PATH", "/usr/local/bin:/usr/bin:/bin");
        env.put("HOME", "/data");
        env.put("PROOT_NO_SECCOMP", "1");
        env.put("PROOT_TMP_DIR", context.getCacheDir().getAbsolutePath());
        env.put("RESONANCE_DATA_ROOT", "/data");
        env.put("RESONANCE_MODEL_AUTO_DOWNLOAD", "0");
        env.put("PYTHONDONTWRITEBYTECODE", "1");
        command.redirectErrorStream(true);
        command.redirectOutput(new File(data, "startup.log"));
        process = command.start();
    }

    static synchronized boolean isRunning() {
        return process != null && process.isAlive();
    }

    private static void writeResolver(Context context, File rootfs) throws IOException {
        ConnectivityManager manager = context.getSystemService(ConnectivityManager.class);
        LinkProperties link = manager == null ? null : manager.getLinkProperties(manager.getActiveNetwork());
        if (link == null || link.getDnsServers().isEmpty()) return;
        StringBuilder resolver = new StringBuilder();
        for (InetAddress address : link.getDnsServers()) {
            resolver.append("nameserver ").append(address.getHostAddress()).append('\n');
        }
        File config = new File(rootfs, "etc/resolv.conf");
        Files.deleteIfExists(config.toPath());
        Files.write(config.toPath(), resolver.toString().getBytes(StandardCharsets.UTF_8));
        Log.i("AutoMindPilot", "Configured resolver from the active Android network");
    }
}
