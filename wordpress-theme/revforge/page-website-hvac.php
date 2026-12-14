<?php
/* Template Name: SEO – Website Agent for HVAC */
$seo = [
    'trade'        => 'HVAC',
    'trade_pl'     => 'HVAC contractors',
    'product'      => 'Website Agent',
    'product_slug' => 'website',
    'hero_h1'      => 'AI That Edits Your HVAC Website to Rank Higher on Google',
    'hero_sub'     => 'The Grittie Website Agent audits your existing HVAC website and makes targeted SEO, AEO, and GEO edits that push you to the top of local search — no redesign, no agency, no waiting.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local rankings within 60–90 days',
    'stat2_val'    => '12+',
    'stat2_label'  => 'on-page SEO signals optimized per page',
    'stat3_val'    => '100%',
    'stat3_label'  => 'AI-driven — no manual edits needed',
    'faqs'         => [
        ['q' => 'What does the Website Agent actually change on my HVAC website?', 'a' => 'The agent audits your existing pages and makes edits to title tags, meta descriptions, heading structure, content depth, schema markup, internal links, and local signals — all the on-page factors that determine where you rank for HVAC searches in your city.'],
        ['q' => 'What is AEO and why does it matter for HVAC contractors?', 'a' => 'Answer Engine Optimization (AEO) structures your content to appear in Google AI Overviews — the AI-generated answers at the top of search results. When a homeowner asks "who is the best HVAC company in Phoenix," AEO helps ensure your business gets mentioned. Grittie scores your pages against 12 AEO signals and edits them accordingly.'],
        ['q' => 'Do I need to rebuild my HVAC website for this to work?', 'a' => 'No — the Website Agent works with your existing site. It makes edits through your connected WordPress installation or via recommendations your developer can apply. The goal is to maximize your current site\'s performance, not start over.'],
        ['q' => 'What is GEO and how does it affect HVAC SEO?', 'a' => 'Generative Engine Optimization (GEO) optimizes your content for AI search tools like Perplexity, ChatGPT, and Google\'s AI-powered results. As more homeowners use AI to find local contractors, GEO ensures your HVAC business appears in those results.'],
    ],
    'cta_h2'       => 'Start ranking higher for HVAC searches in your area',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();
