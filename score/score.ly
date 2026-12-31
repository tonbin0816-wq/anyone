\version "2.24.3"
#(define instr-name "Score")
\include "common.ily"
\include "score_common.ily"
\include "glyphs.ily"
\include "alto1_chords_music.ily"
\include "soprano_score_music.ily"
\include "alto2_score_music.ily"
\include "tenor_score_music.ily"
\include "bari_score_music.ily"
\score {
  \new StaffGroup <<
    \new Staff \with { instrumentName = "Soprano Sax." shortInstrumentName = "Soprano Sax." } << \sopranoSaxS \new Voice \altoOneC >>
    \new Staff \with { instrumentName = "Alto Sax." shortInstrumentName = "Alto Sax." } \altoTwoS
    \new Staff \with { instrumentName = "Tenor Sax." shortInstrumentName = "Tenor Sax." } \tenorSaxS
    \new Staff \with { instrumentName = "Bari. Sax." shortInstrumentName = "Bari. Sax." } \bariSaxS
  >>
  \layout { \customGlyphs #(layout-set-staff-size 16) \context { \Score \override StaffGrouper.staff-staff-spacing = #'((basic-distance . 6.2) (minimum-distance . 4.5) (padding . 0.6)) } }
}
