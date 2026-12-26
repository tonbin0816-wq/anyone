
% 体裁の基準: 「平成キッズコーナー」Alto Sax 1 (A4縦)
% 五線の線間 4.26pt = 1.50mm → 五線高さ 17.04pt
#(set-global-staff-size 17.04)

#(define (not-first-page layout props arg)
   (if (= (chain-assoc-get 'page:page-number props -1) 1)
       empty-stencil
       (interpret-markup layout props arg)))

\paper {
  #(set-paper-size "a4")
  left-margin = 37.4\pt
  right-margin = 37.3\pt
  bottom-margin = 28\pt
  indent = 25.5\pt
  ragged-last = ##f
  ragged-bottom = ##t
  system-system-spacing = #'((basic-distance . 14.2) (minimum-distance . 10) (padding . 1) (stretchability . 0))
  top-system-spacing = #'((basic-distance . 16.2) (minimum-distance . 10) (padding . 1) (stretchability . 0))
  markup-system-spacing = #'((basic-distance . 12) (minimum-distance . 0) (padding . 0.5) (stretchability . 0))

  #(define fonts
     (set-global-fonts
      #:roman "P052"
      #:sans "Noto Sans CJK JP"
      #:typewriter "Noto Sans Mono CJK JP"
      #:factor (/ 17.04 20)))

  bookTitleMarkup = \markup {
    \column {
      \vspace #2.318
      \fill-line { \abs-fontsize #14.6 "Alto Saxophone 2" \null }
      \vspace #0.822
      \fill-line {
        \abs-fontsize #18.25 \override #'(font-name . "Noto Serif CJK JP Bold") "オー・シャンゼリゼ"
      }
      \vspace #0.16
      \fill-line { \abs-fontsize #12.1 "Aux Champs Elysées" }
      \vspace #1.795
    }
  }
  scoreTitleMarkup = ##f
  top-margin = 0\pt
  header-height = 0\pt
  oddHeaderMarkup = \markup \on-the-fly #not-first-page \column { \vspace #1.2 \abs-fontsize #8.6 \fill-line {
    \null
    \concat { "Aux Champs Elysées - " \fromproperty #'page:page-number-string }
    "Alto Saxophone 2"
  } }
  evenHeaderMarkup = \oddHeaderMarkup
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
swingText = \markup \with-dimensions #'(0 . 0) #'(0 . 0) {
  \raise #2.97 \concat { \swingPair \hspace #0.06 \raise #0.9 \fontsize #0 "=" \hspace #-1.16 \swingPair }
}


% ♫=♩³♪ (スウィング指定)
swingTrip = \markup {
  \score {
    \new Staff \with {
      \remove "Staff_symbol_engraver" \remove "Clef_engraver"
      \remove "Time_signature_engraver" \remove "Bar_engraver"
      \override Stem.direction = #UP
    } { \cadenzaOn \tuplet 3/2 { b'4 b'8 } }
    \layout { indent = 0 ragged-right = ##t #(layout-set-staff-size 11)
      \context { \Score \override SpacingSpanner.shortest-duration-space = #1.6 } }
  }
}
swingTripText = \markup \with-dimensions #'(0 . 0) #'(0 . 0) {
  \raise #2.97 \concat { \swingPair \hspace #0.06 \raise #0.9 \fontsize #0 "=" \hspace #-0.9 \swingTrip }
}

\layout {
  \context {
    \Score
    \override BarNumber.font-shape = #'italic
    \override BarNumber.font-size = #-2
    \override BarNumber.break-visibility = #begin-of-line-visible
    barNumberVisibility = #(lambda (bn mp) (> bn 1))
    \override RehearsalMark.font-size = #2
    \override RehearsalMark.padding = #1.4
    \override RehearsalMark.font-series = #'bold
    \override RehearsalMark.stencil =
      #(make-stencil-boxer 0.2 0.45 ly:text-interface::print)
    \override TupletNumber.font-series = #'bold
    \override TupletNumber.font-shape = #'italic
    \override TupletNumber.font-size = #-0.7
    \override TupletBracket.bracket-visibility = ##f
    \override MultiMeasureRest.expand-limit = #1
    \override MultiMeasureRest.thickness = #4
    \override MultiMeasureRest.hair-thickness = #1.6
    \override MultiMeasureRest.bound-padding = #1.2
    \override MultiMeasureRestNumber.font-series = #'bold
    \override MultiMeasureRestNumber.font-shape = #'italic
    \override MultiMeasureRestNumber.font-size = #2
    \override MultiMeasureRestNumber.padding = #0.6
    \autoBeamOff
  }
  \context {
    \Staff
    \override StaffSymbol.thickness = #1.3
  }
}

