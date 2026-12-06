package org.futo.inputmethod.latin.settings;

/**
 * Minimal Java stand-in for the Kotlin `SpacingAndPunctuations` class: the
 * dicttool pipeline only passes instances around (see
 * WordInputEventForPersonalization), so an empty subclassable holder is
 * sufficient offline.
 */
public class SpacingAndPunctuations {
    public SpacingAndPunctuations() {}

    public boolean isWordCodePoint(final int codePoint) {
        return codePoint > 0;
    }
}
