# Regenerates LyricLane.xcodeproj. Needed only after adding or removing source files outside Xcode.
#   gem install xcodeproj && ruby scripts/generate_project.rb
require 'xcodeproj'
Dir.chdir(File.expand_path('..', __dir__))

project = Xcodeproj::Project.new('LyricLane.xcodeproj')
project.root_object.attributes['LastUpgradeCheck'] = '2600'
project.build_configurations.each do |config|
  config.build_settings.merge!(
    'IPHONEOS_DEPLOYMENT_TARGET' => '18.0', 'SWIFT_VERSION' => '5.0',
    'MARKETING_VERSION' => '1.0', 'CURRENT_PROJECT_VERSION' => '1',
    'TARGETED_DEVICE_FAMILY' => '1', 'CODE_SIGN_STYLE' => 'Automatic', 'DEVELOPMENT_TEAM' => '',
    'GENERATE_INFOPLIST_FILE' => 'NO', 'ENABLE_USER_SCRIPT_SANDBOXING' => 'YES')
end

app = project.new_target(:application, 'LyricLane', :ios, '18.0')
widget = project.new_target(:app_extension, 'LyricLaneWidgets', :ios, '18.0')
tests = project.new_target(:unit_test_bundle, 'LyricLaneTests', :ios, '18.0')

add = lambda do |folder, targets|
  root = project.main_group.new_group(folder, folder)
  Dir.glob("#{folder}/**/*.swift").sort.each do |path|
    parts = path.split('/')[1..-2]
    group = parts.reduce(root) { |g, name| g[name] || g.new_group(name, name) }
    file = group.new_file(File.basename(path))
    targets.each { |target| target.source_build_phase.add_file_reference(file) }
  end
  root
end
app_group = add.call('App', [app])
app.resources_build_phase.add_file_reference(app_group.new_file('Assets.xcassets'))
app.resources_build_phase.add_file_reference(app_group.new_file('PrivacyInfo.xcprivacy'))
app_group.new_file('Info.plist')
add.call('Shared', [app, widget])
add.call('Widget', [widget]).new_file('Info.plist')
add.call('AppTests', [tests])

package = project.new(Xcodeproj::Project::Object::XCLocalSwiftPackageReference)
package.relative_path = 'LyricsCore'
project.root_object.package_references << package
[app, tests].each do |target|
  product = project.new(Xcodeproj::Project::Object::XCSwiftPackageProductDependency)
  product.product_name = 'LyricsCore'
  target.package_product_dependencies << product
  build_file = project.new(Xcodeproj::Project::Object::PBXBuildFile)
  build_file.product_ref = product
  target.frameworks_build_phase.files << build_file
end

app.add_dependency(widget)
embed = app.new_copy_files_build_phase('Embed Foundation Extensions')
embed.symbol_dst_subfolder_spec = :plug_ins
embed.add_file_reference(widget.product_reference).settings = { 'ATTRIBUTES' => ['RemoveHeadersOnCopy'] }
tests.add_dependency(app)

settings = lambda { |target, values| target.build_configurations.each { |c| c.build_settings.merge!(values) } }
settings.call(app, 'PRODUCT_BUNDLE_IDENTIFIER' => 'com.lyriclane.app', 'INFOPLIST_FILE' => 'App/Info.plist',
                   'ASSETCATALOG_COMPILER_APPICON_NAME' => 'AppIcon',
                   'ASSETCATALOG_COMPILER_GLOBAL_ACCENT_COLOR_NAME' => 'AccentColor',
                   'LD_RUNPATH_SEARCH_PATHS' => ['$(inherited)', '@executable_path/Frameworks'])
settings.call(widget, 'PRODUCT_BUNDLE_IDENTIFIER' => 'com.lyriclane.app.widgets',
                      'INFOPLIST_FILE' => 'Widget/Info.plist', 'SKIP_INSTALL' => 'YES',
                      'LD_RUNPATH_SEARCH_PATHS' => ['$(inherited)', '@executable_path/Frameworks',
                                                    '@executable_path/../../Frameworks'])
settings.call(tests, 'PRODUCT_BUNDLE_IDENTIFIER' => 'com.lyriclane.app.tests', 'GENERATE_INFOPLIST_FILE' => 'YES',
                     'TEST_HOST' => '$(BUILT_PRODUCTS_DIR)/LyricLane.app/LyricLane',
                     'BUNDLE_LOADER' => '$(TEST_HOST)')
project.save

scheme = Xcodeproj::XCScheme.new
scheme.configure_with_targets(app, tests)
scheme.save_as(project.path, 'LyricLane', true)
