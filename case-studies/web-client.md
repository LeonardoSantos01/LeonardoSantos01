# Caso prático — Site institucional de serviços

Projeto real de cliente, com repositório privado. Esta documentação descreve apenas as soluções técnicas, sem divulgar código, dados ou materiais da cliente.

## Escopo técnico

- **HTML5:** estrutura semântica das páginas, metadados e componentes do site.
- **CSS3 e Sass/SCSS:** organização modular em variáveis, mixins, bases, componentes e seções; layout responsivo.
- **JavaScript:** comportamento do menu mobile e carregamento do mapa mediante interação.
- **Node.js e npm:** ferramentas de desenvolvimento e scripts para compilar e observar alterações do Sass; não há backend Node.js.
- **Git e GitHub:** versionamento.
- **SEO técnico:** metadados, Open Graph e dados estruturados JSON-LD.
- **Privacidade:** fontes locais e carregamento do Google Maps sob demanda.

## Arquitetura

```mermaid
flowchart LR
    A[SCSS modular] --> B[Sass / npm]
    B --> C[CSS compilado]
    D[HTML5] --> E[Navegador]
    C --> E
    F[JavaScript] --> E
    E --> G[Mapa sob interação]
```

## Decisões técnicas

Mantive uma arquitetura estática sem framework para simplificar a manutenção. Os estilos são editados em SCSS e compilados em CSS, enquanto o JavaScript é usado apenas para interações necessárias. O mapa é carregado após uma ação do visitante, reduzindo conexões externas desnecessárias.

As tecnologias descritas foram verificadas nos arquivos do projeto. Não são apresentadas métricas de desempenho, conversão ou conformidade legal não comprovadas.

[Voltar ao perfil](../README.md)
