package android.test;

import junit.framework.TestCase;

/**
 * Minimal AndroidTestCase stub (the com.google.android:android:4.1.1.4
 * artifact on Maven Central ships without android.test) sufficient for
 * compiling the makedict test utilities offline.
 */
public abstract class AndroidTestCase extends TestCase {
    public AndroidTestCase() {}
    public AndroidTestCase(final String name) { super(name); }

    public android.content.Context getContext() {
        return null;
    }
}
