const React = require('react');
const mk = (tag) => { const C = (p) => { const { children, ...rest } = p; return React.createElement(tag, rest, children); }; C.displayName = tag; return C; };
const Svg = (p) => { const { children, style, ...rest } = p; return React.createElement('svg', { xmlns: 'http://www.w3.org/2000/svg', ...rest }, children); };
module.exports = { __esModule: true, default: Svg, Svg,
  G: mk('g'), Path: mk('path'), Circle: mk('circle'), Ellipse: mk('ellipse'), Rect: mk('rect'), Line: mk('line'),
  Polygon: mk('polygon'), Polyline: mk('polyline'), Defs: mk('defs'), LinearGradient: mk('linearGradient'),
  RadialGradient: mk('radialGradient'), Stop: mk('stop'), ClipPath: mk('clipPath'), Mask: mk('mask'), Text: mk('text'),
  TSpan: mk('tspan'), Use: mk('use'), Symbol: mk('symbol'), Pattern: mk('pattern') };
