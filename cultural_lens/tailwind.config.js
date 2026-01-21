module.exports = {
    content: [
      "./config/templates/**/*.html",
      "./appointments/**/*.py",
      "./appointments/templates/**/*.html"
    ],
    theme: { extend: {} },
    plugins: []
  };

  module.exports = {
    content: ["./templates/**/*.html", "./**/*.html", "./**/*.js"],
    theme: {
      extend: {
        spacing: {
          18: "4.5rem",  // 72px
          22: "5.5rem",  // 88px
          26: "6.5rem",  // 104px
        },
        maxHeight: {
          18: "4.5rem",
          22: "5.5rem",
          26: "6.5rem",
        },
      },
    },
    plugins: [],
  };