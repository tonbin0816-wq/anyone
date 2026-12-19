\version "2.24.3"

% 体裁の基準: 「平成キッズコーナー」Alto Sax 1 (A4縦)
% 五線の線間 4.26pt = 1.50mm → 五線高さ 17.04pt
#(set-global-staff-size 17.04)

\paper {
  #(set-paper-size "a4")
  left-margin = 37.4\pt
  right-margin = 37.3\pt
  top-margin = 0\pt
  bottom-margin = 40\pt
  indent = 25.5\pt
  ragged-last = ##f
  ragged-bottom = ##t
  system-system-spacing.basic-distance = 20
  top-system-spacing = #'((basic-distance . 10) (minimum-distance . 10) (padding . 1) (stretchability . 0))

  #(define fonts
     (set-global-fonts
      #:roman "P052"
      #:sans "Noto Sans CJK JP"
      #:typewriter "Noto Sans Mono CJK JP"
      #:factor (/ 17.04 20)))

  bookTitleMarkup = \markup {
    \column {
      \vspace #2.318
      \fill-line { \abs-fontsize #14.6 "Alto Saxophone 1" \null }
      \vspace #0.822
      \fill-line {
        \abs-fontsize #18.25 \override #'(font-name . "Noto Serif CJK JP Bold") "オー・シャンゼリゼ"
      }
      \vspace #0.16
      \fill-line { \abs-fontsize #12.1 "Aux Champs Elysées" }
      \vspace #1.26
    }
  }
  scoreTitleMarkup = ##f
  oddHeaderMarkup = \markup { \null }
  evenHeaderMarkup = \markup { \null }
  oddFooterMarkup = \markup { \null }
  evenFooterMarkup = \markup { \null }
}

\header { title = "x" tagline = ##f }

% ---- スウィング解除の記号 ♫=♫ ----
% 原譜は符頭が小さく(通常の約65%)、2本の8分音符が1つの連桁
swingPair = \markup {
  \score {
    \new Staff \with {
      \remove "Staff_symbol_engraver" \remove "Clef_engraver"
      \remove "Time_signature_engraver" \remove "Bar_engraver"
      \override Stem.direction = #UP
    } { \cadenzaOn b'8[ b'] }
    \layout { indent = 0 ragged-right = ##t #(layout-set-staff-size 11)
      \context { \Score \override SpacingSpanner.shortest-duration-space = #1.6 } }
  }
}
swingText = \markup {
  \raise #2.97 \concat { \swingPair \hspace #0.06 \raise #0.9 \fontsize #0 "=" \hspace #-1.16 \swingPair }
}

\layout {
  \context {
    \Score
    \override BarNumber.font-shape = #'italic
    \override BarNumber.font-size = #-2
    \override BarNumber.break-visibility = #begin-of-line-visible
    barNumberVisibility = #all-bar-numbers-visible
    \override RehearsalMark.font-size = #2
    \override RehearsalMark.padding = #1.4
    \override RehearsalMark.font-series = #'bold
    \override RehearsalMark.stencil =
      #(make-stencil-boxer 0.2 0.45 ly:text-interface::print)
    \override TupletNumber.font-series = #'bold
    \override TupletNumber.font-shape = #'italic
    \override TupletNumber.font-size = #-0.7
  }
  \context {
    \Staff
    \override StaffSymbol.thickness = #1.3
  }
}

altoOne = {
  \clef treble
  \key d \major
  \once \omit Staff.TimeSignature \time 4/4
  \set Score.currentBarNumber = #41
  \mark "E"
  r4\f a''4~ a''8 g''8 \once \override TupletBracket.bracket-visibility = ##f \tuplet 3/2 { fis''16[( g'' fis'')] } e''8 |
  d''8 e''( fis'') d'' c'' b' \tuplet 3/2 { r8 a'( c'') } |
  b'8 g' \tuplet 3/2 { r8 fis'( g') } a' b'( cis''!) e'' |
  r4-\tweak X-offset #-4.33 -\tweak outside-staff-priority ##f -\tweak staff-padding #0 ^\swingText r8 d'' cis''16( e'' g'' bes'') a''( g'' e'' g'') |
  \bar "|"
}

\include "glyphs.ily"

\score {
  \new Staff \altoOne
  \layout { \customGlyphs }
}
