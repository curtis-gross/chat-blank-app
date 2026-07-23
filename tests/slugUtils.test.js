const { extractDomainSlug } = require('../utils/slugUtils');

describe('Domain Slug Extraction', () => {
  test('extracts basic domain', () => {
    expect(extractDomainSlug('google.com')).toBe('google');
  });

  test('removes www prefix', () => {
    expect(extractDomainSlug('www.costco.com')).toBe('costco');
  });

  test('handles subdomains by joining with hyphens', () => {
    // Current logic in index.html: shop.lululemon.com -> shop.lululemon -> shop-lululemon
    expect(extractDomainSlug('shop.lululemon.com')).toBe('shop-lululemon');
  });

  test('handles multiple subdomains', () => {
    expect(extractDomainSlug('support.apple.com')).toBe('support-apple');
  });

  test('handles full URLs with protocols and paths', () => {
    expect(extractDomainSlug('https://www.goodrx.com/search?q=test')).toBe('goodrx');
  });

  test('handles IP addresses or hostnames without dots', () => {
    expect(extractDomainSlug('localhost')).toBe('localhost');
  });
});
