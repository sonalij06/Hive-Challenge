# frozen_string_literal: true
# Cookbook:: docker-challenge
# Recipe:: cleanup

require 'json'
require 'multi_json'
MultiJson.use :json_gem rescue nil

if platform_family?('windows')
  execute 'stop & remove docker-challenge-fixed' do
    command 'docker rm -f docker-challenge-fixed'
    only_if 'docker inspect docker-challenge-fixed'
  end

  execute 'stop & remove metrics-scraper' do
    command 'docker rm -f metrics-scraper'
    only_if 'docker inspect metrics-scraper'
  end

  execute 'remove challenge-net network' do
    command 'docker network rm challenge-net'
    only_if 'docker network inspect challenge-net'
  end
else
  docker_container 'docker-challenge-fixed' do
    force true
    action [:stop, :delete]
  end

  docker_container 'metrics-scraper' do
    force true
    action [:stop, :delete]
  end

  docker_network 'challenge-net' do
    action :delete
  end
end

Chef::Log.info('🧹 Both containers and network removed.')
