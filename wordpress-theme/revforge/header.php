<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
    <meta charset="<?php bloginfo( 'charset' ); ?>">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <link rel="profile" href="https://gmpg.org/xfn/11">

    <!-- Favicons -->
    <link rel="icon" type="image/png" sizes="32x32" href="<?php echo esc_url( get_template_directory_uri() ); ?>/assets/img/favicon-32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="<?php echo esc_url( get_template_directory_uri() ); ?>/assets/img/favicon-16.png">
    <link rel="apple-touch-icon" sizes="180x180" href="<?php echo esc_url( get_template_directory_uri() ); ?>/assets/img/apple-touch-icon.png">
    <link rel="manifest" href="<?php echo esc_url( get_template_directory_uri() ); ?>/assets/img/site.webmanifest">
    <meta name="theme-color" content="#1C1C1A">

    <!-- Preconnect for performance -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="dns-prefetch" href="//www.google-analytics.com">
    <link rel="dns-prefetch" href="//www.googletagmanager.com">

    <?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>

<!-- Skip to content (accessibility) -->
<a class="skip-to-content" href="#main"><?php esc_html_e( 'Skip to content', 'revforge' ); ?></a>

<header class="site-header" id="site-header">
    <div class="header-inner container">

        <a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="site-logo" aria-label="Grittie Home">
            <img src="<?php echo esc_url( get_template_directory_uri() ); ?>/assets/img/grittie-wordmark-reversed.svg" alt="Grittie" height="32" width="auto">
        </a>

        <?php
        wp_nav_menu( [
            'theme_location' => 'primary',
            'menu_class'     => 'primary-nav',
            'container'      => 'nav',
            'container_class'=> 'primary-nav-wrap',
            'container_id'   => 'primary-nav',
            'fallback_cb'    => function() {
                echo '<nav class="primary-nav-wrap" id="primary-nav"><ul class="primary-nav">';
                echo '<li class="menu-item-has-children"><a href="#">Products</a><ul class="sub-menu">';
                echo '<li><a href="' . esc_url( home_url( '/google-ads' ) ) . '">Google Ads Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/facebook-ads' ) ) . '">Facebook &amp; Instagram Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/website' ) ) . '">Website Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/local-services-ads' ) ) . '">Local Services Ads Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/google-business-profile' ) ) . '">Google Business Profile Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/reputation' ) ) . '">Reputation Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/linkedin-ads' ) ) . '">LinkedIn Agent</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/creative-studio' ) ) . '">AI Creative Studio</a></li>';
                echo '</ul></li>';
                echo '<li><a href="' . esc_url( home_url( '/features' ) ) . '">Full Platform</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/pricing' ) ) . '">Pricing</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/blog' ) ) . '">Blog</a></li>';
                echo '<li><a href="' . esc_url( home_url( '/about' ) ) . '">About</a></li>';
                echo '</ul></nav>';
            },
        ] );
        ?>

        <div class="header-actions">
            <a href="<?php echo revforge_app_url(); ?>login" class="btn-link">Log in</a>
            <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-sm">Get Started Free</a>
        </div>

        <button class="hamburger" id="hamburger" aria-label="Toggle menu" aria-expanded="false">
            <span></span>
            <span></span>
            <span></span>
        </button>

    </div>

    <div class="mobile-nav" id="mobile-nav" aria-hidden="true">
        <ul class="mobile-nav-list">
            <li><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a></li>
            <li><a href="<?php echo esc_url( home_url( '/google-ads' ) ); ?>">Google Ads Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/facebook-ads' ) ); ?>">Facebook &amp; Instagram Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/website' ) ); ?>">Website Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/local-services-ads' ) ); ?>">Local Services Ads Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/google-business-profile' ) ); ?>">Google Business Profile Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/reputation' ) ); ?>">Reputation Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/linkedin-ads' ) ); ?>">LinkedIn Agent</a></li>
            <li><a href="<?php echo esc_url( home_url( '/creative-studio' ) ); ?>">AI Creative Studio</a></li>
            <li><a href="<?php echo esc_url( home_url( '/features' ) ); ?>">Full Platform</a></li>
            <li><a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>">Pricing</a></li>
            <li><a href="<?php echo esc_url( home_url( '/blog' ) ); ?>">Blog</a></li>
            <li><a href="<?php echo esc_url( home_url( '/about' ) ); ?>">About</a></li>
        </ul>
        <div class="mobile-nav-cta">
            <a href="<?php echo revforge_app_url(); ?>login" class="btn btn-outline btn-block">Log in</a>
            <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-block">Get Started Free</a>
        </div>
    </div>
</header>

<div id="page-wrap">
