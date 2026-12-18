<?php
/* Template Name: SEO – Website Agent for Plumbing */
$seo = [
    'trade'        => 'Plumbing',
    'trade_pl'     => 'plumbers',
    'product'      => 'Website Agent',
    'product_slug' => 'website',
    'hero_h1'      => 'AI That Edits Your Plumbing Website to Rank Higher on Google',
    'hero_sub'     => 'The Grittie Website Agent audits your existing plumbing website and makes targeted SEO, AEO, and GEO edits — no redesign required, results in 60–90 days.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local rankings within 60–90 days',
    'stat2_val'    => '12+',
    'stat2_label'  => 'on-page SEO signals optimized per page',
    'stat3_val'    => '100%',
    'stat3_label'  => 'AI-driven — no manual edits needed',
    'faqs'         => [
        ['q' => 'What does the Website Agent actually change on my plumbing website?', 'a' => 'The agent audits your existing pages and makes edits to title tags, meta descriptions, heading structure, content depth, schema markup, internal links, and local signals — all the factors that determine where you rank for plumbing searches in your city.'],
        ['q' => 'What is AEO and how does it apply to plumbing contractors?', 'a' => 'Answer Engine Optimization (AEO) structures your content to appear in Google AI Overviews. When a homeowner searches "best plumber near me" and Google generates an AI answer, AEO helps ensure your business gets mentioned. Grittie scores your pages against 12 AEO signals and edits them accordingly.'],
        ['q' => 'Does the Website Agent work with my existing plumbing website?', 'a' => 'Yes — the agent works with what you have. It connects to your WordPress site and makes targeted edits to maximize your current site\'s performance. No rebuild, no migration, no downtime.'],
        ['q' => 'How does GEO help plumbing businesses show up in AI search?', 'a' => 'Generative Engine Optimization optimizes your content for AI search tools like Perplexity, ChatGPT, and Google\'s AI-powered results. As homeowners increasingly use AI to find local plumbers, GEO ensures your business appears in those AI-generated results.'],
    ],
    'cta_h2'       => 'Start ranking higher for plumbing searches in your area',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();
