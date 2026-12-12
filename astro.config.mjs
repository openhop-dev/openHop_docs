// @ts-check
import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import starlight from '@astrojs/starlight';

// https://astro.build/config
export default defineConfig({
	site: 'https://docs.openhop.dev',
	// Preserve the approved Astro 6 / Starlight 0.38 rendering and CSS cascade.
	compressHTML: true,
	scopedStyleStrategy: 'where',
	markdown: { processor: unified() },
	integrations: [
		starlight({
			title: 'openHop Docs',
			description: 'Documentation hub for the openHop ecosystem: Core, Repeater, Modem, Home Assistant, and Unraid projects',
			favicon: '/favicon.png',
			head: [
				{ tag: 'meta', attrs: { property: 'og:image', content: '/openhop_logo.png' } },
				{ tag: 'meta', attrs: { property: 'og:image:alt', content: 'openHop logo' } },
				{ tag: 'meta', attrs: { name: 'twitter:card', content: 'summary_large_image' } },
				{ tag: 'meta', attrs: { name: 'twitter:image', content: '/openhop_logo.png' } },
				{ tag: 'meta', attrs: { name: 'twitter:image:alt', content: 'openHop logo' } },
				{
					tag: 'script',
					content: `(() => {
	try {
		if (typeof localStorage !== 'undefined' && !localStorage.getItem('starlight-theme')) {
			localStorage.setItem('starlight-theme', 'dark');
		}
	} catch {}
})();`,
				},
				{
					tag: 'script',
					content: `(() => {
	const markExternalLinks = () => {
		document.querySelectorAll('a[href]').forEach((link) => {
			const href = link.getAttribute('href');
			if (!href || href.startsWith('#') || href.startsWith('/') || href.startsWith('mailto:') || href.startsWith('tel:') || href.startsWith('javascript:')) return;

			try {
				const url = new URL(href, window.location.href);
				if (url.origin === window.location.origin) return;

				link.target = '_blank';
				const rel = new Set((link.getAttribute('rel') || '').split(/\\s+/).filter(Boolean));
				rel.add('noopener');
				rel.add('noreferrer');
				link.setAttribute('rel', [...rel].join(' '));
			} catch {}
		});
	};

	if (document.readyState === 'loading') {
		document.addEventListener('DOMContentLoaded', markExternalLinks, { once: true });
	} else {
		markExternalLinks();
	}
})();`,
				},
			],
			components: {
				SocialIcons: './src/components/SocialIcons.astro',
			},
			logo: {
				light: './src/assets/openhop-logo.png',
				dark: './src/assets/openhop-logo.png',
				replacesTitle: false,
			},
			customCss: ['./src/styles/brand.css'],
			social: [
				{ icon: 'github', label: 'openHop on GitHub', href: 'https://github.com/openhop-dev' },
			],
			editLink: {
				baseUrl: 'https://github.com/openhop-dev/openHop_docs/edit/dev/',
			},
			sidebar: [
				{ label: 'Start here', slug: 'start-here' },
				{
					label: 'openHop Repeater',
					items: [
						{ label: 'Overview', slug: 'projects/openhop-repeater' },
						{ label: 'What is openHop Repeater?', slug: 'projects/openhop-repeater/what-is-openhop-repeater' },
						{
							label: 'Install and connect',
							collapsed: true,
							items: [
								'projects/openhop-repeater/setup',
								'projects/openhop-repeater/installation',
								'projects/openhop-repeater/first-boot',
								'projects/openhop-repeater/hardware-setup',
								'projects/openhop-repeater/openhop-usb-and-tcp-setup',
								'projects/openhop-repeater/kiss-setup',
								'projects/openhop-repeater/docker',
								'projects/openhop-repeater/proxmox-lxc',
							],
						},
						{
							label: 'Radios and forwarding',
							collapsed: true,
							items: [
								'projects/openhop-repeater/multi-radio',
								'projects/openhop-repeater/network-planning',
								'projects/openhop-repeater/performance-tuning',
								'projects/openhop-repeater/cad-calibration',
								'projects/openhop-repeater/transport-keys',
								'projects/openhop-repeater/policies',
							],
						},
						{
							label: 'Operate and monitor',
							collapsed: true,
							items: [
								'projects/openhop-repeater/web-dashboard',
								'projects/openhop-repeater/sensors',
								'projects/openhop-repeater/letsmesh-integration',
								'projects/openhop-repeater/identity-management',
								{ label: 'MCP agent setup', slug: 'projects/openhop-repeater/mcp' },
								'projects/openhop-repeater/mcp-activity',
								'projects/openhop-repeater/plugins',
								'projects/openhop-repeater/backup-and-updates',
								'projects/openhop-repeater/troubleshooting',
							],
						},
						{
							label: 'Reference and development',
							collapsed: true,
							items: [
								'projects/openhop-repeater/config-file',
								'projects/openhop-repeater/api-reference',
								'projects/openhop-repeater/mcp-tools',
								'projects/openhop-repeater/mcp-reference',
								'projects/openhop-repeater/plugin-administration',
								'projects/openhop-repeater/plugin-development',
								'projects/openhop-repeater/plugin-catalogue-policy',
								'projects/openhop-repeater/development',
								'projects/openhop-repeater/changelog',
								'projects/openhop-repeater/uninstallation',
								'projects/openhop-repeater/home',
							],
						},
					],
				},
				{ label: 'openHop Modem', collapsed: true, items: [{ autogenerate: { directory: 'projects/openhop-modem' } }] },
				{ label: 'openHop Core (developers)', collapsed: true, items: [{ autogenerate: { directory: 'projects/openhop-core' } }] },
				{ label: 'Home Assistant Integration', collapsed: true, items: [{ autogenerate: { directory: 'projects/openhop-ha-integration' } }] },
				{ label: 'Home Assistant Add-on', collapsed: true, items: [{ autogenerate: { directory: 'projects/openhop-ha-addon' } }] },
				{ label: 'openHop for Unraid', collapsed: true, items: [{ autogenerate: { directory: 'projects/openhop-unraid' } }] },
				{
					label: 'About this documentation',
					collapsed: true,
					items: [
						{ label: 'Overview', slug: '' },
						{ label: 'Source baseline and maintenance', slug: 'documentation-status' },
						{ label: 'Contributing', slug: 'contributing' },
					],
				},
			],
		}),
	],
});
