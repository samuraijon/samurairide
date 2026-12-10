/**
 * Google AdSense settings, read from the build environment.
 *
 * Nothing is loaded and no ad space is reserved until PUBLIC_ADSENSE_CLIENT holds
 * a real publisher id, so a local build and a preview without the variable are
 * unchanged. Set it in the host's environment (or a local .env file, which is
 * gitignored) as:
 *
 *   PUBLIC_ADSENSE_CLIENT=ca-pub-0000000000000000
 *
 * The id is public by design: it appears in the page source and in ads.txt.
 */

const raw = (import.meta.env.PUBLIC_ADSENSE_CLIENT ?? '').trim();

/** True only for a well-formed publisher id, so a typo cannot ship a broken script. */
export const adsEnabled = /^ca-pub-\d{16}$/.test(raw);

/** Example: ca-pub-1234567890123456 */
export const adsClient = adsEnabled ? raw : '';

/** The ads.txt form of the same id: pub-1234567890123456 */
export const adsPublisher = adsEnabled ? raw.replace('ca-pub-', 'pub-') : '';
