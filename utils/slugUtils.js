/**
 * Extract a slug from a URL search parameter or hostname.
 * Replicates the logic from existing index.html for consistency.
 * e.g. "www.costco.com" -> "costco"
 * e.g. "shop.lululemon.com" -> "shop-lululemon"
 */
function extractDomainSlug(input) {
  if (!input) return '';

  let hostname = input;
  try {
    // Robustly extract hostname if it's a full URL
    if (input.includes('://') || input.includes('?')) {
      if (!input.startsWith('http')) {
        input = 'https://' + input;
      }
      const urlObj = new URL(input);
      hostname = urlObj.hostname;
    } else {
        // Just a hostname string
        hostname = input.replace(/^https?:\/\//, '');
    }
  } catch (e) {
    // Fallback if URL parsing fails
    hostname = input.replace(/^https?:\/\//, '');
  }

  // Remove www.
  hostname = hostname.replace(/^www\./, '');

  // Split by dot
  const parts = hostname.split('.');

  // Remove TLD (last part) if there is more than 1 part
  if (parts.length > 1) {
    parts.pop();
  }

  // Join remaining parts with hyphens
  return parts.join('-');
}

module.exports = { extractDomainSlug };
