(function () {
  'use strict';

  var MEASUREMENT_ID = 'G-L9TTK0SBD1';

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () {
    window.dataLayer.push(arguments);
  };

  var tag = document.createElement('script');
  tag.async = true;
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(MEASUREMENT_ID);
  document.head.appendChild(tag);

  window.gtag('js', new Date());
  window.gtag('config', MEASUREMENT_ID, { send_page_view: true });

  function track(name, params) {
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
  }

  var META_PIXEL_ID = '1840036114089247';

  try {
    if (!window.fbq) {
      var fbqStub = function () {
        if (fbqStub.callMethod) {
          fbqStub.callMethod.apply(fbqStub, arguments);
        } else {
          fbqStub.queue.push(arguments);
        }
      };
      fbqStub.push = fbqStub;
      fbqStub.loaded = true;
      fbqStub.version = '2.0';
      fbqStub.queue = [];
      window.fbq = fbqStub;
      if (!window._fbq) window._fbq = fbqStub;
      var pixelTag = document.createElement('script');
      pixelTag.async = true;
      pixelTag.src = 'https://connect.facebook.net/en_US/fbevents.js';
      document.head.appendChild(pixelTag);
    }
    window.fbq('init', META_PIXEL_ID);
    window.fbq('track', 'PageView');
  } catch (e) {
    // Meta Pixel failures must not affect GA4 measurement.
  }

  function trackMeta(eventName, params, isCustom) {
    try {
      if (typeof window.fbq === 'function') {
        window.fbq(isCustom ? 'trackCustom' : 'track', eventName, params || {});
      }
    } catch (e) {
      // Ignore Meta Pixel errors so GA4 tracking continues.
    }
  }

  function cleanLabel(link) {
    var label = (link.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 120);
    if (!label && link.querySelector) {
      var image = link.querySelector('img[alt]');
      if (image) label = (image.getAttribute('alt') || '').trim().slice(0, 120);
    }
    return label;
  }

  function trackGatewayView() {
    var gateways = Array.prototype.slice.call(document.querySelectorAll('[data-affiliate-funnel-gateway="true"]'));
    if (!gateways.length) return;

    function emit(gateway) {
      var placement = gateway.getAttribute('data-placement') || '';
      track('affiliate_gateway_view', {
        page_path: window.location.pathname,
        placement: placement
      });
      trackMeta('ViewContent', {
        content_name: placement,
        content_category: 'affiliate_gateway',
        page_path: window.location.pathname
      });
    }

    if (!('IntersectionObserver' in window)) {
      gateways.forEach(emit);
      return;
    }

    // The gateway element spans the whole comparison block, so a 25%
    // intersection ratio can exceed the viewport height and never fire.
    // Use a 5% threshold so "reached the comparison block" is recorded.
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting || entry.intersectionRatio < 0.05) return;
        emit(entry.target);
        observer.unobserve(entry.target);
      });
    }, { threshold: [0.05] });

    gateways.forEach(function (gateway) { observer.observe(gateway); });
  }
  var seenAffiliateImpressions = [];

  function trackAffiliateImpressions() {
    var containers = Array.prototype.slice.call(document.querySelectorAll('[data-partner-id]'));
    if (!containers.length) return;

    function emit(container) {
      var partnerId = container.getAttribute('data-partner-id') || '';
      var offerId = container.getAttribute('data-offer-id') || '';
      var ctaPosition = container.getAttribute('data-cta-position') || '';
      var placementContainer = container.closest && container.closest('[data-placement]');
      var placement = placementContainer ? (placementContainer.getAttribute('data-placement') || '') : '';
      var key = partnerId + '|' + offerId + '|' + placement + '|' + ctaPosition;
      if (seenAffiliateImpressions.indexOf(key) !== -1) return;
      seenAffiliateImpressions.push(key);
      track('affiliate_impression', {
        provider: partnerId,
        offer_id: offerId,
        placement: placement,
        cta_position: ctaPosition,
        source_path: window.location.pathname
      });
      if (partnerId === 'assign') {
        track('affiliate_assign_impression', {
          placement: placement,
          cta_position: ctaPosition,
          source_path: window.location.pathname
        });
      }
    }

    if (!('IntersectionObserver' in window)) {
      containers.forEach(emit);
      return;
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting || entry.intersectionRatio < 0.25) return;
        emit(entry.target);
        observer.unobserve(entry.target);
      });
    }, { threshold: [0.25] });
    containers.forEach(function (container) { observer.observe(container); });
  }

  function initializeTracking() {
    trackGatewayView();
    trackAffiliateImpressions();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeTracking, { once: true });
  } else {
    initializeTracking();
  }

  document.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('a[href]');
    if (!link) return;

    var absolute;
    try {
      absolute = new URL(link.getAttribute('href') || '', window.location.href);
    } catch (e) {
      return;
    }

    var label = cleanLabel(link);
    var sourcePath = window.location.pathname;
    var targetPath = absolute.pathname;

    if (/\/review\.html$/.test(targetPath)) {
      track('career_review_click', {
        link_url: absolute.href,
        link_text: label,
        source_path: sourcePath
      });
      trackMeta('CareerReviewClick', {
        link_url: absolute.href,
        link_text: label,
        source_path: sourcePath
      }, true);
    }

    if (link.getAttribute('data-affiliate-funnel-link') === 'true') {
      track('affiliate_funnel_click', {
        target_path: targetPath,
        source_path: sourcePath,
        source_surface: link.getAttribute('data-affiliate-funnel-source') || '',
        link_text: label
      });
    }

    var partnerContainer = link.closest && link.closest('[data-partner-id]');
    if (partnerContainer && absolute.origin !== window.location.origin) {
      var placementContainer = link.closest('[data-placement]');
      var partnerId = partnerContainer.getAttribute('data-partner-id') || '';
      var offerId = partnerContainer.getAttribute('data-offer-id') || '';
      var placement = placementContainer ? (placementContainer.getAttribute('data-placement') || '') : '';
      var ctaContainer = link.closest('[data-cta-position]');
      var ctaPosition = ctaContainer
        ? (ctaContainer.getAttribute('data-cta-position') || '')
        : (link.closest('.partner-banner') ? 'banner' : 'card-bottom');
      track('affiliate_click', {
        provider: partnerId,
        offer_id: offerId,
        placement: placement,
        cta_position: ctaPosition,
        source_path: sourcePath,
        link_url: absolute.href,
        link_text: label
      });
      if (partnerId === 'assign') {
        track('affiliate_assign_click', {
          placement: placement,
          cta_position: ctaPosition,
          source_path: sourcePath,
          link_url: absolute.href,
          link_text: label
        });
      }
      track('affiliate_partner_click', {
        partner_id: partnerId,
        offer_id: offerId,
        placement: placement,
        cta_position: ctaPosition,
        link_url: absolute.href,
        link_text: label,
        source_path: sourcePath
      });
      trackMeta('AffiliateClick', {
        partner_id: partnerId,
        offer_id: offerId,
        placement: placement,
        cta_position: ctaPosition,
        source_path: sourcePath,
        link_url: absolute.href,
        link_text: label
      }, true);
    }

    if (absolute.origin === window.location.origin && /\/(?:ja|en)\/articles\//.test(targetPath) && !/\/articles\/$/.test(targetPath)) {
      track('internal_article_click', {
        target_path: targetPath,
        link_text: label,
        source_path: sourcePath
      });

      if (link.closest && link.closest('.pv-related')) {
        track('related_article_click', {
          target_path: targetPath,
          link_text: label,
          source_path: sourcePath
        });
      }

      if (/\/(?:ja|en)\/articles\/$/.test(sourcePath)) {
        track('article_library_click', {
          target_path: targetPath,
          link_text: label,
          source_path: sourcePath
        });
      }
    }

    if (absolute.origin === window.location.origin && /\/ja\/topics\//.test(targetPath)) {
      track('topic_guide_click', {
        target_path: targetPath,
        link_text: label,
        source_path: sourcePath
      });
    }

    if (absolute.origin !== window.location.origin) {
      track('outbound_click', {
        link_url: absolute.href,
        link_domain: absolute.hostname,
        link_text: label,
        source_path: sourcePath
      });
    }
  }, true);

  var sentDepth = {};
  function checkDepth() {
    var doc = document.documentElement;
    var max = Math.max(doc.scrollHeight - window.innerHeight, 1);
    var pct = Math.round((window.scrollY / max) * 100);
    [50, 90].forEach(function (threshold) {
      if (pct >= threshold && !sentDepth[threshold]) {
        sentDepth[threshold] = true;
        track('scroll_depth', {
          percent_scrolled: threshold,
          page_path: window.location.pathname
        });
      }
    });
  }

  window.addEventListener('scroll', checkDepth, { passive: true });
})();
