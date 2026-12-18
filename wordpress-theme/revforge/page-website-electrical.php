<?php
/* Template Name: SEO – Website Agent for Electrical */
$seo = [
    'trade'        => 'Electrical',
    'trade_pl'     => 'electricians',
    'product'      => 'Website Agent',
    'product_slug' => 'website',
    'hero_h1'      => 'AI That Edits Your Electrical Contractor Website to Rank Higher on Google',
    'hero_sub'     => 'The Grittie Website Agent audits your existing electrical contractor website and makes targeted SEO, AEO, and GEO edits — no redesign required.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local rankings within 60–90 days',
    'stat2_val'    => '12+',
    'stat2_label'  => 'on-page SEO signals optimized per page',
    'stat3_val'    => '100%',
    'stat3_label'  => 'AI-driven — no manual edits needed',
    'faqs'         => [
        ['q' => 'What does the Website Agent change on my electrical contractor website?', 'a' => 'The agent audits your existing pages and edits title tags, meta descriptions, heading structure, content, schema markup, internal links, and local signals — the on-page factors that determine where you rank for electrical searches in your city.'],
        ['q' => 'What is AEO and why should electricians care about it?', 'a' => 'Answer Engine Optimization (AEO) structures your content to appear in Google AI Overviews. When a homeowner asks "who is a licensed electrician near me," AEO helps your business get mentioned in the AI-generated answer. Grittie scores your pages against 12 AEO signals and makes edits accordingly.'],
        ['q' => 'Does the Website Agent work with my existing electrical contractor website?', 'a' => 'Yes — the agent connects to your WordPress site and makes targeted edits to maximize performance. No redesign, no migration. Your existing site starts ranking better.'],
        ['q' => 'How does the Website Agent help with panel upgrade and EV charger searches?', 'a' => 'The agent identifies high-value keywords for your area — like "electrical panel upgrade [city]" or "EV charger installation [city]" — and optimizes or creates dedicated pages for each service, maximizing your visibility for the searches that drive the most revenue.'],
    ],
    'cta_h2'       => 'Start ranking higher for electrical searches in your service area',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();
