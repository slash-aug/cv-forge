% Ported from ai-job-search (MIT): cover_letters/cover.cls
% Intro Options
\ProvidesClass{cover}[2024/04/30 Cover letter class]
\NeedsTeXFormat{LaTeX2e}
\DeclareOption{print}{\def\@cv@print{}}
\DeclareOption*{%
  \PassOptionsToClass{\CurrentOption}{article}
}
\ProcessOptions\relax
\LoadClass[a4paper]{article}

% Package Imports
\usepackage[a4paper, hmargin=2.3cm, vmargin=2.3cm]{geometry}
\usepackage[hidelinks]{hyperref}
\usepackage[usenames,dvipsnames]{xcolor}
\usepackage{titlesec}
\usepackage[absolute]{textpos}
\usepackage{fontspec,xltxtra,xunicode}
\usepackage{ragged2e}

% Publications
\usepackage{cite}
\renewcommand\refname{\vskip -1.5cm}

% Color definitions
\definecolor{date}{HTML}{666666}
\definecolor{primary}{HTML}{2b2b2b}
\definecolor{headings}{HTML}{6A6A6A}
\definecolor{subheadings}{HTML}{333333}

% The same family as the CV (see cvfonts.sty). \cvregular and \cvbold select it below.
\RequirePackage{cvfonts}
\setmainfont{\cvfontreg}[Color=primary, Path=\cvfontpath, BoldFont=\cvfontbold, ItalicFont=\cvfontita, BoldItalicFont=\cvfontboldita]
\setsansfont{\cvfontreg}[Mapping=tex-text, Path=\cvfontpath, BoldFont=\cvfontbold, ItalicFont=\cvfontita, BoldItalicFont=\cvfontboldita]
\newfontfamily\cvregular{\cvfontreg}[Path=\cvfontpath]
\newfontfamily\cvbold{\cvfontbold}[Path=\cvfontpath]

% Justified text keeps every word whole: a hyphenated line break splits a keyword
% in the PDF text layer that ATS parsers read. Extra stretch avoids overfull lines.
\hyphenpenalty=10000
\exhyphenpenalty=10000
\emergencystretch=3em
% No first-line indent, like the CV; each block adds its own fixed gap below.
\setlength{\parindent}{0pt}
\setlength{\JustifyingParindent}{0pt}% ragged2e's \justifying restores this one
% One space after a period, like the CV (LaTeX's default widens sentence gaps).
\frenchspacing

% Date command
\setlength{\TPHorizModule}{1mm}
\setlength{\TPVertModule}{1mm}
\newcommand{\lastupdated}{\begin{textblock}{60}(155,5)
\color{date}\cvregular\fontsize{8pt}{10pt}\selectfont 
Last Updated on \today
\end{textblock}}

% Name command
\newcommand{\namesection}[3]{
\centering{
\fontsize{40pt}{60pt}
\cvregular\selectfont #1 
\cvbold\selectfont #2
} \\[5pt]
\centering{
\color{headings}
\cvregular\fontsize{11pt}{14pt}\selectfont #3}
\noindent\makebox[\linewidth]{\color{headings}\rule{\paperwidth}{0.0pt}}
\vspace{0pt}
}

% Section seperators
\titlespacing{\section}{0pt}{0pt}{0pt}
\titlespacing{\subsection}{0pt}{0pt}{0pt}
\newcommand{\sectionsep}{\vspace{8pt}}

% Headings command
\titleformat{\section}{\color{headings}
\scshape\cvbold\fontsize{16pt}{24pt}\selectfont \raggedright\uppercase}{}{0em}{}

% Subeadings command
\titleformat{\subsection}{
\color{subheadings}\cvbold\fontsize{12pt}{12pt}\selectfont\bfseries\uppercase}{}{0em}{}

\newcommand{\runsubsection}[1]{
\color{subheadings}\cvbold\fontsize{12pt}{12pt}\selectfont\bfseries\uppercase {#1} \normalfont}

% Descriptors command
\newcommand{\descript}[1]{
\color{subheadings}\raggedright\scshape\cvregular\fontsize{11pt}{13pt}\selectfont {#1 \\} \normalfont}

% Location command
\newcommand{\location}[1]{
\color{headings}\raggedright\cvregular\fontsize{10pt}{12pt}\selectfont {#1\\} \normalfont}

% Bullet Lists with fewer gaps command
\newenvironment{tightemize}{
\vspace{-\topsep}\begin{itemize}\itemsep1pt \parskip0pt \parsep0pt}
{\end{itemize}\vspace{-\topsep}}

% Cover Letter
\newcommand{\companyname}[1]{\raggedright\cvbold\fontsize{12pt}{14pt}\selectfont #1\par\vspace{14pt}\normalfont}

\newcommand{\companyaddress}[1]{\raggedright\cvregular\fontsize{11pt}{13pt}\selectfont {#1 \\}\mbox{}\\\mbox{}\\ \normalfont}

\newcommand{\currentdate}[1]{\raggedleft\cvregular\fontsize{11pt}{13pt}\selectfont #1\par\vspace{4pt}\normalfont}

% Letter content command
\newcommand{\lettercontent}[1]{\justifying\cvregular\fontsize{11pt}{13pt}\selectfont #1\par\vspace{10pt}\normalfont}

\newcommand{\closing}[1]{\raggedright\cvregular\fontsize{11pt}{13pt}\selectfont #1\par\vspace{20pt}\normalfont}

\newcommand{\signature}[1]{\raggedright\cvregular\fontsize{11pt}{13pt}\selectfont #1\par\normalfont}