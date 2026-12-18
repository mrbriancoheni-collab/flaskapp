<?php
/* Template Name: SEO – Website Agent for Landscaping */
$seo = [
    'trade'        => 'Landscaping',
    'trade_pl'     => 'landscaping companies',
    'product'      => 'Website Agent',
    'product_slug' => 'website',
    'hero_h1'      => 'AI That Edits Your Landscaping Website to Rank Higher on Google',
    'hero_sub'     => 'The Grittie Website Agent audits your existing landscaping website and makes targeted SEO, AEO, and GEO edits that push you to the top of local search — no agency, no waiting.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local rankings within 60–90 days',
    'stat2_val'    => '12+',
    'stat2_label'  => 'on-page SEO signals optimized per page',
    'stat3_val'    => '100%',
    'stat3_label'  => 'AI-driven — no manual edits needed',
    'faqs'         => [
        ['q' => 'What does the Website Agent change on my landscaping website?', 'a' => 'The agent audits your existing pages and edits title tags, meta descriptions, heading structure, content, schema markup, internal links, and local signals — the on-page factors that determine where you rank for landscaping searches in your area.'],
        ['q' => 'How does AEO help landscaping companies appear in Google AI results?', 'a' => 'Answer Engine Optimization structures your content to appear in Google AI Overviews. When a homeowner asks "who does landscaping near me," AEO helps your business appear in the AI-generated answer at the top of the page. Grittie scores your pages against 12 AEO signals.'],
        ['q' => 'Does the Website Agent handle seasonal landscaping content?', 'a' => 'Yes — the agent understands seasonal demand for lawn care, spring cleanup, irrigation, and fall prep, and keeps your content and pages optimized for the right keywords throughout the year to capture search demand when it peaks.'],
        ['q' => 'Does the Website Agent work with my existing landscaping website?', 'a' => 'Yes — the agent connects to your WordPress site and makes targeted edits to maximize performance for landscaping keywords in your market. No redesign or migration required.'],
    ],
    'cta_h2'       => 'Start ranking higher for landscaping searches in your service area',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();
