# frozen_string_literal: true
# Cookbook:: docker-challenge
# Attributes:: default
#
# Override these in your environment, role, or node JSON.

# ── Fixed Challenge Container (Container 1) ───────────────────────────────────
default['docker_challenge']['challenge_image'] = 'sonalijain0605/docker-challenge-solved-sonali'
default['docker_challenge']['challenge_tag']   = 'latest'
default['docker_challenge']['challenge_host_port'] = '80'

# ── Metrics Scraper Container (Container 2) ───────────────────────────────────
default['docker_challenge']['scraper_image'] = 'metrics-scraper'
default['docker_challenge']['scraper_tag']   = 'latest'
default['docker_challenge']['scraper_host_port'] = '5000'

# ── Shared Network ────────────────────────────────────────────────────────────
default['docker_challenge']['network_name'] = 'challenge-net'
