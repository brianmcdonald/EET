/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'export',
  basePath: '/add',
  assetPrefix: '/add/',
  images: {
    unoptimized: true,
  },
  trailingSlash: true,
}

module.exports = nextConfig
