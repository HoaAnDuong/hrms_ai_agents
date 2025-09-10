import path from 'path';
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import proxyOptions from './proxyOptions';
import Icons from 'unplugin-icons/vite'; // Import unplugin-icons

// https://vitejs.dev/config/
export default defineConfig({
	plugins: [
		vue(),
		Icons({}) // Add the icons plugin
	],
	server: {
		port: 8080,
		host: '0.0.0.0',
		proxy: proxyOptions
	},
	resolve: {
		alias: {
			'@': path.resolve(__dirname, 'src')
		}
	},
	build: {
		outDir: '../hrms_ai_agents/public/hrms_ai_agents', // Changed output dir
		emptyOutDir: true,
		target: 'es2015',
	},
});

