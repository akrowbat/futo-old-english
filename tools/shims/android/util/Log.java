package android.util;

/**
 * Minimal functional android.util.Log for running dicttool on a plain JVM
 * (the android-all jar's Log hits native methods). Prepend this jar to the
 * classpath. Only the constants/methods dicttool touches are implemented.
 */
public class Log {
    public static final int DEBUG = 3;
    public static final int INFO = 4;
    public static final int WARN = 5;
    public static final int ERROR = 6;
    public static final int ASSERT = 7;

    private static String tag(String t) { return t == null ? "Log" : t; }

    public static int v(String tag, String msg) { return println(DEBUG, tag, msg); }
    public static int v(String tag, String msg, Throwable tr) { return println(DEBUG, tag, msg + "\n" + tr); }
    public static int d(String tag, String msg) { return println(DEBUG, tag, msg); }
    public static int d(String tag, String msg, Throwable tr) { return println(DEBUG, tag, msg + "\n" + tr); }
    public static int i(String tag, String msg) { return println(INFO, tag, msg); }
    public static int i(String tag, String msg, Throwable tr) { return println(INFO, tag, msg + "\n" + tr); }
    public static int w(String tag, String msg) { System.err.println(tag + ": " + msg); return 0; }
    public static int w(String tag, String msg, Throwable tr) { System.err.println(tag + ": " + msg); tr.printStackTrace(); return 0; }
    public static int w(String tag, Throwable tr) { tr.printStackTrace(); return 0; }
    public static int e(String tag, String msg) { System.err.println(tag + ": " + msg); return 0; }
    public static int e(String tag, String msg, Throwable tr) { System.err.println(tag + ": " + msg); tr.printStackTrace(); return 0; }
    public static int wtf(String tag, String msg) { return e(tag, msg); }
    public static int wtf(String tag, String msg, Throwable tr) { return e(tag, msg, tr); }
    public static int println(int priority, String tag, String msg) {
        System.out.println(tag + ": " + msg); return 0;
    }
    public static boolean isLoggable(String tag, int level) { return false; }
    public static String getStackTraceString(Throwable tr) {
        if (tr == null) return "";
        java.io.StringWriter sw = new java.io.StringWriter();
        tr.printStackTrace(new java.io.PrintWriter(sw));
        return sw.toString();
    }
}
