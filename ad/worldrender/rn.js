const React = require('react');
module.exports = { View: (p) => React.createElement('div', null, p.children), StyleSheet: { absoluteFill: {}, create: (s) => s }, Platform: { OS: 'ios' } };
