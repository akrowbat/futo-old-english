package org.futo.inputmethod.latin;

import java.util.Locale;

/**
 * Minimal Java stand-in for the Kotlin `Subtypes` object, covering only the
 * member used by LocaleUtils' custom-script locale branch. Enough to compile
 * and run the dicttool pipeline offline; the real app uses the Kotlin class.
 */
public final class Subtypes {
    public static final Subtypes INSTANCE = new Subtypes();

    public Locale getLocale(final String localeString) {
        return Locale.forLanguageTag(localeString.replace("__#", "-"));
    }

    private Subtypes() {}
}
