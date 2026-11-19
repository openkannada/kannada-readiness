// SPDX-FileCopyrightText: 2026 The Open Kannada Authors
// SPDX-License-Identifier: MIT OR Apache-2.0
// What this Mac offers for Kannada, as JSON: keyboards, voices, spell checking, speech recognition, OCR.

import AppKit
import AVFoundation
import Carbon
import Foundation
import Speech
import Vision

func inputSources() -> [String] {
    let list = TISCreateInputSourceList(nil, true).takeRetainedValue() as! [TISInputSource]
    return list.compactMap { source -> String? in
        guard let raw = TISGetInputSourceProperty(source, kTISPropertyInputSourceID) else { return nil }
        return Unmanaged<CFString>.fromOpaque(raw).takeUnretainedValue() as String
    }.filter { $0.lowercased().contains("kannada") || $0.hasSuffix("-kn") || $0.hasSuffix(".kn") }.sorted()
}

let text = VNRecognizeTextRequest()
text.recognitionLevel = .accurate
let report: [String: Any] = [
    "os": ProcessInfo.processInfo.operatingSystemVersionString,
    "kannada_input_sources": inputSources(),
    "kannada_voices": AVSpeechSynthesisVoice.speechVoices().filter { $0.language.hasPrefix("kn") }.map { "\($0.name) \($0.language)" },
    "spell_checker_languages_kn": NSSpellChecker.shared.availableLanguages.filter { $0.hasPrefix("kn") },
    "spell_checker_languages_en": NSSpellChecker.shared.availableLanguages.filter { $0.hasPrefix("en") }.count,
    "speech_recognizer_kn": SFSpeechRecognizer.supportedLocales().map { $0.identifier }.filter { $0.hasPrefix("kn") },
    "speech_recognizer_en": SFSpeechRecognizer.supportedLocales().map { $0.identifier }.filter { $0.hasPrefix("en") }.count,
    "text_recognition_kn": ((try? text.supportedRecognitionLanguages()) ?? []).filter { $0.hasPrefix("kn") },
]
let data = try JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
print(String(data: data, encoding: .utf8)!)
