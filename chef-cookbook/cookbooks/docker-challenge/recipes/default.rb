# Cookbook:: docker-challenge
# Recipe:: default

require 'json'
require 'multi_json'
MultiJson.use :json_gem rescue nil

net_name = node['docker_challenge']['network_name'] || 'challenge-net'
scraper_img = "#{node['docker_challenge']['scraper_image']}:#{node['docker_challenge']['scraper_tag']}"
challenge_img = "#{node['docker_challenge']['challenge_image']}:#{node['docker_challenge']['challenge_tag']}"
scraper_port = node['docker_challenge']['scraper_host_port'] || '5000'
challenge_port = node['docker_challenge']['challenge_host_port'] || '80'

haproxy_cfg = File.expand_path('../files/default/haproxy.cfg', __dir__)

if platform_family?('windows')
  # ── Windows Native Execution (via Docker CLI) ──────────────────────────────
  execute 'create docker network' do
    command "docker network create #{net_name}"
    not_if "docker network inspect #{net_name} >NUL 2>&1"
  end

  execute 'run metrics-scraper' do
    command "docker run -d --name metrics-scraper --network #{net_name} -p #{scraper_port}:5000 --restart unless-stopped #{scraper_img}"
    not_if "docker container inspect metrics-scraper >NUL 2>&1"
  end

  execute 'start metrics-scraper if stopped' do
    command 'docker start metrics-scraper'
    only_if "docker container inspect metrics-scraper >NUL 2>&1"
    not_if "docker container inspect -f \"{{.State.Running}}\" metrics-scraper 2>NUL | findstr /i true"
  end

  execute 'run docker-challenge-fixed' do
    command "docker run -d --name docker-challenge-fixed --network #{net_name} -p #{challenge_port}:80 -v \"#{haproxy_cfg}:/usr/local/etc/haproxy/haproxy.cfg:ro\" --restart unless-stopped #{challenge_img}"
    not_if "docker container inspect docker-challenge-fixed >NUL 2>&1"
  end

  execute 'start docker-challenge-fixed if stopped' do
    command 'docker start docker-challenge-fixed'
    only_if "docker container inspect docker-challenge-fixed >NUL 2>&1"
    not_if "docker container inspect -f \"{{.State.Running}}\" docker-challenge-fixed 2>NUL | findstr /i true"
  end

else
  # ── Linux / WSL Execution (via Chef Docker Custom Resources) ────────────────
  docker_installation_package 'default' do
    action :create
    not_if { system('which docker >/dev/null 2>&1') }
  end

  docker_service 'default' do
    action [:create, :start]
    not_if { system('docker info >/dev/null 2>&1') }
  end

  docker_network net_name do
    action :create
  end

  docker_image node['docker_challenge']['scraper_image'] do
    tag node['docker_challenge']['scraper_tag']
    action :pull_if_missing
  end

  docker_container 'metrics-scraper' do
    image scraper_img
    container_name 'metrics-scraper'
    port ["#{scraper_port}:5000"]
    network_mode net_name
    restart_policy 'unless-stopped'
    action :run
  end

  docker_image node['docker_challenge']['challenge_image'] do
    tag node['docker_challenge']['challenge_tag']
    action :pull_if_missing
  end

  docker_container 'docker-challenge-fixed' do
    image challenge_img
    container_name 'docker-challenge-fixed'
    port ["#{challenge_port}:80"]
    network_mode net_name
    volumes ["#{haproxy_cfg}:/usr/local/etc/haproxy/haproxy.cfg:ro"]
    restart_policy 'unless-stopped'
    action :run
  end
end

Chef::Log.info('✅ Both containers are running!')
Chef::Log.info("   Challenge:       http://localhost:#{challenge_port}")
Chef::Log.info("   Metrics Scraper: http://localhost:#{scraper_port}/metrics")
