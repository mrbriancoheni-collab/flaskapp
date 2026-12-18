<?php
/* Template Name: SEO – Website Agent for Roofing */
$seo = [
    'trade'        => 'Roofing',
    'trade_pl'     => 'roofing contractors',
    'product'      => 'Website Agent',
    'product_slug' => 'website',
    'hero_h1'      => 'AI That Edits Your Roofing Website to Rank Higher on Google',
    'hero_sub'     => 'The Grittie Website Agent audits your existing roofing website and makes targeted SEO, AEO, and GEO edits that push you to the top of local search — no agency, no waiting.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local rankings within 60–90 days',
    'stat2_val'    => '12+',
    'stat2_label'  => 'on-page SEO signals optimized per page',
    'stat3_val'    => '100%',
    'stat3_label'  => 'AI-driven — no manual edits needed',
    'faqs'         => [
        ['q' => 'What does the Website Agent change on my roofing website?', 'a' => 'The agent audits your existing pages and edits title tags, meta descriptions, heading structure, content, schema markup, internal links, and local signals — the on-page factors that determine where you rank for roofing searches in your area.'],
        ['q' => 'How does AEO help roofing contractors appear in AI search results?', 'a' => 'Answer Engine Optimization structures your content to appear in Google AI Overviews. When a homeowner asks "who does roof replacement near me," AEO helps your business appear in the AI answer. Grittie scores pages against 12 AEO signals and edits them to maximize inclusion.'],
        ['q' => 'Does the Website Agent work with my current roofing website?', 'a' => 'Yes — the agent works with your existing WordPress site. No redesign required. It makes targeted edits to maximize your current site\'s performance for roofing keywords.'],
        ['q' => 'How does the Website Agent help after a storm or hail event?', 'a' => 'The agent can quickly update your site to target storm damage repair keywords when weather events hit your area, maximizing your visibility at exactly the right time for high-intent "storm damage roof repair" searches.'],
    ],
    'cta_h2'       => 'Start ranking higher for roofing searches in your service area',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();
