<?php
/* Template Name: SEO – Website Agent for Pest Control */
$seo = [
    'trade'        => 'Pest Control',
    'trade_pl'     => 'pest control companies',
    'product'      => 'Website Agent',
    'product_slug' => 'website',
    'hero_h1'      => 'AI That Edits Your Pest Control Website to Rank Higher on Google',
    'hero_sub'     => 'The Grittie Website Agent audits your existing pest control website and makes targeted SEO, AEO, and GEO edits — no redesign required, results in 60–90 days.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local rankings within 60–90 days',
    'stat2_val'    => '12+',
    'stat2_label'  => 'on-page SEO signals optimized per page',
    'stat3_val'    => '100%',
    'stat3_label'  => 'AI-driven — no manual edits needed',
    'faqs'         => [
        ['q' => 'What does the Website Agent change on my pest control website?', 'a' => 'The agent audits your existing pages and edits title tags, meta descriptions, heading structure, content, schema markup, internal links, and local signals — the factors that determine where you rank for pest control searches in your city.'],
        ['q' => 'How does AEO help pest control companies show up in Google AI results?', 'a' => 'Answer Engine Optimization structures your content to appear in Google AI Overviews. When a homeowner searches "best pest control company near me," AEO helps your business appear in the AI-generated answer. Grittie optimizes against 12 AEO signals.'],
        ['q' => 'Does the agent help with seasonal pest control content?', 'a' => 'Yes — the agent understands seasonal patterns and can update your site with timely content for ant season, termite season, rodent season, and other high-search periods in your area, maximizing visibility when demand is highest.'],
        ['q' => 'Does the Website Agent work with my existing pest control website?', 'a' => 'Yes — the agent works with your current WordPress site and makes targeted edits to maximize performance. No redesign, no migration. Your existing site starts ranking better for pest control keywords in your market.'],
    ],
    'cta_h2'       => 'Start ranking higher for pest control searches in your area',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();
