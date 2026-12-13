# Case study — Service business website

A real client project with a private repository. This case study describes technical solutions only, without disclosing client code, data or assets.

## Technical scope

- **HTML5:** semantic page structure, metadata and site components.
- **CSS3 and Sass/SCSS:** modular variables, mixins, base styles, components and sections; responsive layout.
- **JavaScript:** mobile menu behavior and loading the map after user interaction.
- **Node.js and npm:** development tooling and Sass build/watch scripts; no Node.js backend.
- **Git and GitHub:** version control.
- **Technical SEO:** metadata, Open Graph and JSON-LD structured data.
- **Privacy:** self-hosted fonts and on-demand Google Maps loading.

## Architecture

```mermaid
flowchart LR
    A[Modular SCSS] --> B[Sass / npm]
    B --> C[Compiled CSS]
    D[HTML5] --> E[Browser]
    C --> E
    F[JavaScript] --> E
    E --> G[Interactive map loading]
```

## Technical decisions

A static, framework-free architecture simplifies maintenance. Styles are edited in SCSS and compiled to CSS, while JavaScript handles necessary interactions. The map loads after visitor interaction to reduce unnecessary external connections.

Technology use was verified in the project files. No unverified performance, conversion or legal compliance claims are made.

[Back to profile](../README.en.md)
