from typing import Generator
from GGTestUtils import sleep_with_log
from pytest import fixture, mark
from src.IoTUtils import IoTUtils, JSON_FILE
from src.GGTestUtils import GGTestUtils, ComponentDeploymentInfo
from src.SystemInterface import SystemInterface

import json
import time
import src.GGLSetup as ggl_setup


@fixture(scope="function")
def gg_util_obj(request) -> Generator[GGTestUtils, None, None]:
    aws_account = request.config.getoption("--aws-account")
    s3_bucket = request.config.getoption("--s3-bucket")
    region = request.config.getoption("--region")
    ggl_cli_path = request.config.getoption("--ggl-cli-path")

    gg_util_obj = GGTestUtils(aws_account, s3_bucket, region, ggl_cli_path)

    yield gg_util_obj

    gg_util_obj.cleanup()


@fixture(scope="function")
def iot_obj(request) -> Generator[IoTUtils, None, None]:
    region = request.config.getoption("--region")
    commit_id = request.config.getoption("--commit-id")
    iot_obj = IoTUtils(region)

    iot_obj.set_up_core_device()
    ggl_setup.setup_greengrass_lite(commit_id, region)

    yield iot_obj

    ggl_setup.clean_up()
    iot_obj.clean_up()


@fixture(scope="function")    # Runs for each test function
def system_interface() -> Generator[SystemInterface, None, None]:
    interface = SystemInterface()

    # yield the instance of the class to the tests.
    yield interface

    # This section is called AFTER the test is run.
    pass


#As a developer, I can use the local cli to deploy a single component to a device locally without cloud intervention.
def test_Deployment_1_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # I check cli to get list of local deployments and verify it has 0 deployments in ANY state
    # GG_LITE CLI doesn't support this yet.

    # I install the component SampleComponentWithConfiguration version 1.0.0 from local store
    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"
    assert (gg_util_obj.create_local_deployment(
        None, component_recipe_dir, "SampleComponentWithConfiguration=1.0.0"))
    # TODO: We can use the CLI to verify that a local deployment has finished once that feature exists
    # For now, check if the expected component is running within a timeout.
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1

    # I can check the cli to see the status of component SampleComponentWithConfiguration is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING")

    # I can check the cli to see the component SampleComponentWithConfiguration is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # I can check the cli to get list of local deployments and verify it has 1 deployments in SUCCEEDED state
    # GG_LITE CLI doesn't support this yet.


#As a developer, I can use the local cli to deploy multiple components to a device locally without cloud intervention.
def test_Deployment_1_T2(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # I install the following components from local store
    #   | SampleComponentWithConfiguration | 1.0.0 |
    #   | SampleComponentWithArtifacts     | 1.0.0 |
    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"
    assert (gg_util_obj.create_local_deployment(
        None, component_recipe_dir, "SampleComponentWithConfiguration=1.0.0"))
    # TODO: We can use the CLI to verify that a local deployment has finished once that feature exists
    # For now, check if the expected component is running within a timeout.
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1

    component_recipe_dir = "./components/SampleComponentWithArtifacts/1.0.0/recipe/"
    component_artifacts_dir = "./components/local_artifacts/"
    assert (gg_util_obj.create_local_deployment(
        component_artifacts_dir, component_recipe_dir,
        "SampleComponentWithArtifacts=1.0.0"))
    # TODO: We can use the CLI to verify that a local deployment has finished once that feature exists
    # For now, check if the expected component is running within a timeout.
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithArtifacts") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1

    # I can check the cli to see the status of component SampleComponentWithConfiguration is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING")

    # I can check the cli to see the component SampleComponentWithConfiguration is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # I can check the cli to see the status of component SampleComponentWithArtifacts is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        "SampleComponentWithArtifacts") == "RUNNING")

    # I can check the cli to see the component SampleComponentWithArtifacts is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.


# As a developer, I can use the local cli to deploy a single component with component configuration to a device locally without cloud intervention.
# TODO: Update test when merge/reset is supported for local deployments.
# Test is modified to read default config instead of the merge config, since merge/reset configuration is not supported for local deployment yet in GG_LITE
def test_Deployment_1_T3(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # I install the component SampleComponentWithConfiguration version 1.0.0 from local store with configuration
    #   | key                                          | value          |
    #   | SampleComponentWithConfiguration:MyConfigKey | NewConfigValue |
    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"
    assert (gg_util_obj.create_local_deployment(
        None, component_recipe_dir, "SampleComponentWithConfiguration=1.0.0")
            is True)

    # TODO: We can use the CLI to verify that a local deployment has finished once that feature exists
    # For now, check if the expected component is running within a timeout.
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1

    # I can check the cli to see the status of component SampleComponentWithConfiguration is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING")

    # I can check the cli to see the component SampleComponentWithConfiguration is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # the SampleComponentWithConfiguration log eventually contains the line "running generic sample with version 1.0.0 with configuration value NewConfigValue" within 60 seconds
    assert (system_interface.monitor_journalctl_for_message(
        "ggl.SampleComponentWithConfiguration.service",
        "running generic sample with version 1.0.0 with configuration value MyConfigDefaultValue",
        timeout=20) is True)


# As a developer, I can use the local cli to deploy multiple components to a device locally without
# cloud intervention and check the list of components using CLI.
def test_Deployment_1_T6(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):

    # I install the following components from local store
    #   | SampleComponentWithConfiguration | 1.0.0 |
    #   | SampleComponentWithArtifacts     | 1.0.0 |
    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"
    assert (gg_util_obj.create_local_deployment(
        None, component_recipe_dir, "SampleComponentWithConfiguration=1.0.0"))
    # TODO: We can use the CLI to verify that a local deployment has finished once that feature exists
    # For now, check if the expected component is running within a timeout.
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1

    component_recipe_dir = "./components/SampleComponentWithArtifacts/1.0.0/recipe/"
    component_artifacts_dir = "./components/local_artifacts/"
    assert (gg_util_obj.create_local_deployment(
        component_artifacts_dir, component_recipe_dir,
        "SampleComponentWithArtifacts=1.0.0"))
    # TODO: We can use the CLI to verify that a local deployment has finished once that feature exists
    # For now, check if the expected component is running within a timeout.
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithArtifacts") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1

    # I can check the cli to see the status of component SampleComponentWithConfiguration is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING")

    # I can check the cli to see the component SampleComponentWithConfiguration is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # I can check the cli to see the status of component SampleComponentWithArtifacts is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        "SampleComponentWithArtifacts") == "RUNNING")

    # I can check the cli to see the component SampleComponentWithArtifacts is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # I can check cli to get list of components and verify version and state of following components
    #   | SampleComponentWithConfiguration | 1.0.0 | RUNNING |
    #   | SampleComponentWithArtifacts     | 1.0.0 | RUNNING |
    # GG_LITE CLI doesn't support this yet.


# As a developer, I can use the local cli to deploy a single broken component to a device and check its failure status and cause.
def test_Deployment_1_T12(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    # I check cli to get list of local deployments and verify it has 0 deployments in ANY state
    # GG_LITE CLI doesn't support this yet.

    # I create a local deployment dep with the following components:
    #   | HelloWorldBroken | 1.0.0 |
    component_recipe_dir = "./components/HelloWorldBroken/1.0.0/recipe/"

    # I perform the local deployment dep without waiting for the result and persist the deployment id
    # TODO: Persist the deployment ID. Since CLI doesn't support the features the deployment id is saved for, we don't need it yet.
    assert (gg_util_obj.create_local_deployment(None, component_recipe_dir,
                                                "HelloWorldBroken=1.0.0"))

    # I can check the cli to see the status of component HelloWorldBroken is BROKEN
    # TODO: Use a proper timeout. Old testing framework uses 30 * timeoutMultiplier seconds
    timeout = 30
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "HelloWorldBroken") == "BROKEN":
            break
        sleep_with_log(1)
        timeout -= 1

    # I can check the cli to see the component HelloWorldBroken is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # I can check the cli to see the status of the deployment dep contains:
    #   | Detailed Status          | FAILED_ROLLBACK_NOT_REQUESTED            |
    #   | Deployment Error Stack   | COMPONENT_BROKEN                         |
    #   | Deployment Error Types   | USER_COMPONENT_ERROR                     |
    #   | Deployment Failure Cause | Service HelloWorldBroken in broken state |
    # GG_LITE CLI doesn't support this yet.

    # I can check the cli to get list of local deployments and verify it has 1 deployments in FAILED state
    # GG_LITE CLI doesn't support this yet.


#As a device application owner, I can deploy configuration with updated components to a thing group.
def test_Deployment_3_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    new_thing_group_result = iot_obj.add_thing_to_thing_group(
        new_thing_name, new_thing_group_name)
    assert new_thing_group_result is True

    # I upload component "HelloWorld" version "1.0.0" from the local store
    component_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # Give 5 sec for cloud to calculate artifact checksum and make it "DEPLOYABLE"
    sleep_with_log(5)

    # When I create a deployment configuration for deployment Deployment1 with components
    #   | HelloWorld | 1.0.0 |
    # And I deploy the configuration for deployment Deployment1
    deployment_id_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [component_cloud_name], "Deployment1")["deploymentId"]
    assert deployment_id_1 is not None

    print(deployment_id_1)

    # Then the deployment Deployment1 completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id_1) == "SUCCEEDED")

    # And I can check the cli to see the status of component HelloWorld is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        component_cloud_name[0]) == "RUNNING")

    # And I can check the cli to see the component HelloWorld is running with version 1.0.0
    # GG_LITE CLI doesn't support this yet.

    # I upload component "HelloWorld" version "1.0.1" from the local store
    component_cloud_name1 = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.1"])

    # Give 5 sec for cloud to calculate artifact checksum and make it "DEPLOYABLE"
    sleep_with_log(5)

    # When I create a deployment configuration for deployment Deployment1 with components
    #   | HelloWorld | 1.0.1 |
    # And I deploy the configuration for deployment Deployment2
    deployment_id_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [component_cloud_name1], "Deployment2")["deploymentId"]
    assert deployment_id_2 is not None

    # Then the deployment Deployment2 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_2) == "SUCCEEDED")

    # And I can check the cli to see the status of component HelloWorld is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        component_cloud_name1[0]) == "RUNNING")


# Scenario: Deployment-3-T2: As a device application owner, I can deploy configuration to a thing group which removes a component.
def test_Deployment_3_T2(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):

    # Get an auto generated thing group to which the thing is added.
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    new_thing_group_result = iot_obj.add_thing_to_thing_group(
        new_thing_name, new_thing_group_name)
    assert new_thing_group_result is True

    # When I upload component "HelloWorld" version "1.0.0" from the local store
    # Then I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # When I upload component "SampleComponent" version "1.0.0" from the local store
    # Then I ensure component "SampleComponent" version "1.0.0" exists on cloud within 60 seconds
    sample_component_cloud_name = gg_util_obj.upload_component_with_versions(
        "SampleComponent", ["1.0.0"])

    # When I create a deployment configuration for deployment Deployment1 with components
    #    | HelloWorld      | 1.0.0 |
    #    | SampleComponent | 1.0.0 |
    # And I deploy the configuration for deployment Deployment1

    deployment_id_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [hello_world_cloud_name, sample_component_cloud_name],
        "Deployment1")["deploymentId"]
    assert deployment_id_1 is not None

    # Then the deployment Deployment1 completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id_1) == "SUCCEEDED")

    # And I can check the cli to see the status of component HelloWorld is RUNNING
    # And I can check the cli to see the component HelloWorld is running with version 1.0.0
    assert (system_interface.check_systemctl_status_for_component(
        hello_world_cloud_name[0]) == "RUNNING")

    # And I can check the cli to see the status of component SampleComponent is RUNNING
    # And I can check the cli to see the component SampleComponent is running with version 1.0.0
    assert (system_interface.check_systemctl_status_for_component(
        sample_component_cloud_name[0]) == "RUNNING")

    # When I upload component "HelloWorld" version "1.0.1" from the local store
    # Then I ensure component "HelloWorld" version "1.0.1" exists on cloud within 60 seconds
    hello_world_cloud_name_1 = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.1"])

    # When I create a deployment configuration for deployment Deployment2 with components
    #    | HelloWorld | 1.0.1 |
    # And I deploy the configuration for deployment Deployment2

    deployment_id_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [hello_world_cloud_name_1], "Deployment2")["deploymentId"]
    assert deployment_id_2 is not None

    # Then the deployment Deployment2 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_2) == "SUCCEEDED")

    # And I can check the cli to see the status of component HelloWorld is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        hello_world_cloud_name_1[0]) == "RUNNING")
    # And I can check the cli to see the component HelloWorld is running with version 1.0.1
    # GG CLI doesn't yet support this.

    # And I can check the cli to see the component SampleComponent is not listed
    assert (system_interface.check_systemctl_status_for_component(
        sample_component_cloud_name[0]) == "NOT_RUNNING")


# Scenario: Deployment-3-T3: As a device application owner, if a component is broken and I deploy a fix it should succeed
def test_Deployment_3_T3(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    new_thing_group_result = iot_obj.add_thing_to_thing_group(
        new_thing_name, new_thing_group_name)
    assert new_thing_group_result is True

    # When I upload component "BrokenComponent" version "1.0.0" from the local store
    # Then I ensure component "BrokenComponent" version "1.0.0" exists on cloud within 60 seconds
    broken_component_cloud_name = gg_util_obj.upload_component_with_versions(
        "BrokenComponent", ["1.0.0"])

    # And I create a deployment configuration for deployment FirstDeployment with components
    #     | BrokenComponent | 1.0.0 |
    # And I deploy the configuration for deployment FirstDeployment

    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [broken_component_cloud_name], "FirstDeployment")["deploymentId"]

    assert deployment_id is not None

    # Then the deployment FirstDeployment completes with FAILED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")

    # And I wait for 10 seconds
    sleep_with_log(10)

    # And I can check the cli to see the status of component BrokenComponent is BROKEN
    # GG LITE CLI cannot yet do this, so we rely on systemctl.
    assert (system_interface.check_systemctl_status_for_component(
        broken_component_cloud_name[0]) == "NOT_RUNNING")

    # When I upload component "BrokenComponent" version "1.0.2" from the local store
    # Then I ensure component "BrokenComponent" version "1.0.2" exists on cloud within 60 seconds
    broken_component_v2_cloud_name = gg_util_obj.upload_component_with_versions(
        "BrokenComponent", ["1.0.2"])

    # And I create a deployment configuration for deployment SecondDeployment with components
    #     | BrokenComponent | 1.0.2 |
    # And I deploy the configuration for deployment SecondDeployment

    deployment_id_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [broken_component_v2_cloud_name], "SecondDeployment")["deploymentId"]
    assert deployment_id_2 is not None

    # Then the deployment SecondDeployment completes with SUCCEEDED within 60 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        60, deployment_id_2) == "SUCCEEDED")

    # And I can check the cli to see the status of component BrokenComponent is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        broken_component_v2_cloud_name[0]) == "RUNNING")


# Scenario: Deployment-3-T4: As a device application owner, if a component is broken and I deploy a fix that doesn't work it should fail
def test_Deployment_3_T4(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    new_thing_group_result = iot_obj.add_thing_to_thing_group(
        new_thing_name, new_thing_group_name)
    assert new_thing_group_result is True

    # When I upload component "BrokenComponent" version "1.0.0" from the local store
    # Then I ensure component "BrokenComponent" version "1.0.0" exists on cloud within 60 seconds
    broken_component_cloud_name = gg_util_obj.upload_component_with_versions(
        "BrokenComponent", ["1.0.0"])

    # And I create a deployment configuration for deployment FirstDeployment with components
    #     | BrokenComponent | 1.0.0 |
    # And I deploy the configuration for deployment FirstDeployment

    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [broken_component_cloud_name], "FirstDeployment")["deploymentId"]

    assert deployment_id is not None

    # Then the deployment FirstDeployment completes with FAILED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")

    # And I wait for 10 seconds
    sleep_with_log(10)

    # And I can check the cli to see the status of component BrokenComponent is BROKEN
    # GG LITE CLI cannot yet do this, so we rely on systemctl.
    assert (system_interface.check_systemctl_status_for_component(
        broken_component_cloud_name[0]) == "NOT_RUNNING")

    # When I upload component "BrokenComponent" version "1.0.1" from the local store
    # Then I ensure component "BrokenComponent" version "1.0.1" exists on cloud within 60 seconds
    broken_component_v1_cloud_name = gg_util_obj.upload_component_with_versions(
        "BrokenComponent", ["1.0.1"])

    # And I create a deployment configuration for deployment SecondDeployment with components
    #     | BrokenComponent | 1.0.1 |
    # And I deploy the configuration for deployment SecondDeployment

    deployment_id_v1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [broken_component_v1_cloud_name], "SecondDeployment")["deploymentId"]
    assert deployment_id_v1 is not None

    # Then the deployment SecondDeployment completes with FAILED within 60 seconds
    # And I can check the cli to see the status of component BrokenComponent is BROKEN
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        60, deployment_id_v1) == "FAILED")


# Scenario: Deployment-3-T5: As a device application owner, if a component is broken and I deploy a different component it should proceed as usual
def test_Deployment_3_T5(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    new_thing_group_result = iot_obj.add_thing_to_thing_group(
        new_thing_name, new_thing_group_name)
    assert new_thing_group_result is True

    # When I upload component "BrokenComponent" version "1.0.0" from the local store
    # Then I ensure component "BrokenComponent" version "1.0.0" exists on cloud within 60 seconds
    broken_component_cloud_name = gg_util_obj.upload_component_with_versions(
        "BrokenComponent", ["1.0.0"])

    # And I create a deployment configuration for deployment FirstDeployment with components
    #     | BrokenComponent | 1.0.0 |
    # And I deploy the configuration for deployment FirstDeployment

    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [broken_component_cloud_name], "FirstDeployment")["deploymentId"]

    assert deployment_id is not None

    # Then the deployment FirstDeployment completes with FAILED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")

    # And I wait for 10 seconds
    sleep_with_log(10)

    # And I can check the cli to see the status of component BrokenComponent is BROKEN
    # GG LITE CLI cannot yet do this, so we rely on systemctl.
    assert (system_interface.check_systemctl_status_for_component(
        broken_component_cloud_name[0]) == "NOT_RUNNING")

    # When I upload component "HelloWorld" version "1.0.0" from the local store
    # Then I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # Give 5 sec for cloud to calculate artifact checksum and make it "DEPLOYABLE"
    sleep_with_log(5)

    # When I create a deployment configuration for deployment Deployment2 with components
    #     | HelloWorld | 1.0.0 |
    # And I deploy the configuration for deployment Deployment2
    deployment_id_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name),
        [hello_world_cloud_name], "Deployment2")["deploymentId"]
    assert deployment_id_1 is not None

    # Then the deployment Deployment2 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_1) == "SUCCEEDED")


# Scenario: Deployment-5-T1: As a device application owner, I can remove a common component
# from one of the groups the device belongs to from a local deployment.
# Based on LiteCanary deployment-5.feature Deployment-5-T1.
def test_Deployment_5_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    thing_name = iot_obj.thing_name

    # Create two thing groups and add the device to both
    first_group = iot_obj.generate_thing_group_name(
        iot_obj.generate_random_id())
    assert iot_obj.add_thing_to_thing_group(thing_name, first_group) is True

    second_group = iot_obj.generate_thing_group_name(
        iot_obj.generate_random_id())
    assert iot_obj.add_thing_to_thing_group(thing_name, second_group) is True

    component_recipe_dir = "./components/Component2Bundle/1.0.0/recipe/"

    # Install Component2Base (which depends on Component2Dependency) into FirstThingGroup
    assert gg_util_obj.create_local_deployment(None,
                                               component_recipe_dir,
                                               "Component2Base=1.0.0",
                                               group_name=first_group)

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "Component2Base") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "Component2Base") == "RUNNING"
    assert system_interface.check_systemctl_status_for_component(
        "Component2Dependency") == "FINISHED"

    # Install Component2Base into SecondThingGroup as well
    assert gg_util_obj.create_local_deployment(None,
                                               component_recipe_dir,
                                               "Component2Base=1.0.0",
                                               group_name=second_group)

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "Component2Base") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "Component2Base") == "RUNNING"

    # Remove Component2Base from FirstThingGroup only
    assert gg_util_obj.create_local_deployment(
        None,
        None,
        None,
        group_name=first_group,
        remove_components=["Component2Base"])

    # Wait for the remove deployment to settle
    for _ in range(30):
        sleep_with_log(1)

    # Component2Base should still be RUNNING because it's still in SecondThingGroup
    assert system_interface.check_systemctl_status_for_component(
        "Component2Base") == "RUNNING"
    assert system_interface.check_systemctl_status_for_component(
        "Component2Dependency") == "FINISHED"


# Scenario: Deployment-5-T2: As a device application owner, I can remove a common component from one of the group the device belongs to from an IoT Jobs deployment
def test_Deployment_5_T2(gg_util_obj: GGTestUtils, iot_obj: IoTUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added. <-- can I set inside the fixture?
    first_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    first_thing_group_name = iot_obj.generate_thing_group_name(id)
    first_thing_group_result = iot_obj.add_thing_to_thing_group(
        first_thing_name, first_thing_group_name)
    assert first_thing_group_result is True

    # When I upload component "Component2BaseCloud" version "1.0.0" from the local store
    # Then I ensure component "Component2BaseCloud" version "1.0.0" exists on cloud within 60 seconds
    Component2BaseCloud_cloud_name = gg_util_obj.upload_component_with_versions(
        "Component2BaseCloud", ["1.0.0"])

    # When I create a deployment configuration for deployment FirstDeployment and thing group FirstThingGroup with components
    #     | Component2BaseCloud | 1.0.0 |
    # And I deploy the configuration for deployment FirstDeployment

    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(first_thing_group_name),
        [Component2BaseCloud_cloud_name], "FirstDeployment")["deploymentId"]

    # Then the deployment FirstDeployment completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "SUCCEEDED")

    # Get thing added to NewThingGroup.
    id = iot_obj.generate_random_id()
    second_thing_group_name = iot_obj.generate_thing_group_name(id)
    second_thing_group_result = iot_obj.add_thing_to_thing_group(
        first_thing_name, second_thing_group_name)
    assert second_thing_group_result is True

    # When I create a deployment configuration for deployment SecondDeployment and thing group NewThingGroup with components
    #     | Component2BaseCloud | 1.0.0 |
    # And I deploy the configuration for deployment SecondDeployment
    deployment_id_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(second_thing_group_name),
        [Component2BaseCloud_cloud_name], "SecondDeployment")["deploymentId"]

    # Then the deployment SecondDeployment completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_2) == "SUCCEEDED")

    # Then I can check the cli to see the status of component Component2BaseCloud is RUNNING
    assert system_interface.check_systemctl_status_for_component(
        Component2BaseCloud_cloud_name[0]) == "RUNNING"

    # This following step removes the Component2BaseCloud from the first group
    # When I create an empty deployment configuration for deployment ThirdDeployment and thing group FirstThingGroup
    # And I deploy the configuration for deployment ThirdDeployment
    deployment_id_3 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(first_thing_group_name), [],
        "ThirdDeployment")["deploymentId"]

    # Then the deployment ThirdDeployment completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_3) == "SUCCEEDED")

    # Then I can check the cli to see the status of component Component2BaseCloud is RUNNING
    assert system_interface.check_systemctl_status_for_component(
        Component2BaseCloud_cloud_name[0]) == "RUNNING"


# Scenario: Deployment-7-T3: As a device application owner, I can deploy from IoT Jobs different set of components to the device belonging to multiple thing groups
def test_Deployment_7_T3(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    first_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    first_thing_group_name = iot_obj.generate_thing_group_name(id)
    first_thing_group_result = iot_obj.add_thing_to_thing_group(
        first_thing_name, first_thing_group_name)
    assert first_thing_group_result is True

    # When I upload component "Component2BaseCloud" version "1.0.0" from the local store
    # Then I ensure component "Component2BaseCloud" version "1.0.0" exists on cloud within 60 seconds
    Component2BaseCloud_cloud_name = gg_util_obj.upload_component_with_versions(
        "Component2BaseCloud", ["1.0.0"])
    assert Component2BaseCloud_cloud_name is not None

    # When I create a deployment configuration for deployment FirstDeployment and thing group
    # FirstThingGroup with components
    #     | Component2BaseCloud | 1.0.0 |
    # And I deploy the configuration for deployment FirstDeployment
    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(first_thing_group_name),
        [Component2BaseCloud_cloud_name], "FirstDeployment")["deploymentId"]
    assert deployment_id is not None

    # Then the deployment FirstDeployment completes with SUCCEEDED within 180 seconds
    assert gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "SUCCEEDED"

    # When I create a new thing group
    id = iot_obj.generate_random_id()
    second_thing_group_name = iot_obj.generate_thing_group_name(id)
    second_thing_group_result = iot_obj.add_thing_to_thing_group(
        first_thing_name, second_thing_group_name)
    assert second_thing_group_result is True

    # When I upload component "HelloWorld" version "1.0.0" from the local store
    # Then I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # When I create a deployment configuration for deployment SecondDeployment and thing
    # group NewThingGroup with components
    #     | HelloWorld | 1.0.0 |
    # And I deploy the configuration for deployment SecondDeployment

    deployment_id_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(second_thing_group_name),
        [hello_world_cloud_name], "SecondDeployment")["deploymentId"]

    # Then the deployment SecondDeployment completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_1) == "SUCCEEDED")

    # Then I can check the cli to see the status of component HelloWorld is RUNNING
    assert system_interface.check_systemctl_status_for_component(
        hello_world_cloud_name[0]) == "RUNNING"
    # Then I can check the cli to see the status of component Component2BaseCloud is RUNNING
    assert system_interface.check_systemctl_status_for_component(
        Component2BaseCloud_cloud_name[0]) == "RUNNING"


# Scenario: Deployment-7-T4: As a device application owner, I can deploy from IoT Jobs a common component to thing groups the device belongs to
def test_Deployment_7_T4(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    first_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    first_thing_group_name = iot_obj.generate_thing_group_name(id)
    first_thing_group_result = iot_obj.add_thing_to_thing_group(
        first_thing_name, first_thing_group_name)
    assert first_thing_group_result is True

    # When I upload component "Component2BaseCloud" version "1.0.0" from the local store
    # Then I ensure component "Component2BaseCloud" version "1.0.0" exists on cloud within 60 seconds
    Component2BaseCloud_cloud_name = gg_util_obj.upload_component_with_versions(
        "Component2BaseCloud", ["1.0.0"])

    # When I create a deployment configuration for deployment FirstDeployment and thing
    # group FirstThingGroup with components
    #     | Component2BaseCloud | 1.0.0 |
    # And I deploy the configuration for deployment FirstDeployment

    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(first_thing_group_name),
        [Component2BaseCloud_cloud_name], "FirstDeployment")["deploymentId"]

    # Then the deployment FirstDeployment completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "SUCCEEDED")

    # When I create a new thing group
    id = iot_obj.generate_random_id()
    second_thing_group_name = iot_obj.generate_thing_group_name(id)
    second_thing_group_result = iot_obj.add_thing_to_thing_group(
        first_thing_name, second_thing_group_name)
    assert second_thing_group_result is True

    # When I upload component "HelloWorld" version "1.0.0" from the local store
    # Then I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # When I create a deployment configuration for deployment SecondDeployment and thing group NewThingGroup with components
    #     | HelloWorld | 1.0.0 |
    #     | Component2BaseCloud | 1.0.0 |
    # And I deploy the configuration for deployment SecondDeployment

    deployment_id_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(second_thing_group_name),
        [hello_world_cloud_name, Component2BaseCloud_cloud_name],
        "SecondDeployment")["deploymentId"]

    # Then the deployment SecondDeployment completes with SUCCEEDED within 300 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        300, deployment_id_1) == "SUCCEEDED")

    # Then I can check the cli to see the status of component HelloWorld is RUNNING
    assert system_interface.check_systemctl_status_for_component(
        hello_world_cloud_name[0]) == "RUNNING"

    # Then I can check the cli to see the status of component Component2BaseCloud is RUNNING
    assert system_interface.check_systemctl_status_for_component(
        Component2BaseCloud_cloud_name[0]) == "RUNNING"


# Scenario: Deployment-8-T1: As a device application owner, I can publish a series of
# configurations using different groups and the device receives them all
def test_Deployment_8_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Given kernel registered as a Thing with thing group GroupA
    a_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    a_thing_group_name = iot_obj.generate_thing_group_name(id)
    a_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, a_thing_group_name)
    assert a_thing_group_result is True

    # Given I add the device to thing group GroupB
    id = iot_obj.generate_random_id()
    b_thing_group_name = iot_obj.generate_thing_group_name(id)
    b_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, b_thing_group_name)
    assert b_thing_group_result is True

    # And I add the device to thing group GroupC
    id = iot_obj.generate_random_id()
    c_thing_group_name = iot_obj.generate_thing_group_name(id)
    c_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, c_thing_group_name)
    assert c_thing_group_result is True

    # And I am revising the recipe file of a component componentGroupA
    recipe_group_A = gg_util_obj.create_recipe_file("componentGroupA")
    assert recipe_group_A is not None

    # And I update my cloud component using my recipe file
    # Then my cloud component should exist
    component_group_A_cloud_name = gg_util_obj.upload_component_from_recipe(
        recipe_group_A)
    assert component_group_A_cloud_name is not None

    # Given I am revising the recipe file of a component componentGroupB
    recipe_group_B = gg_util_obj.create_recipe_file("componentGroupB")
    assert recipe_group_B is not None

    # And I update my cloud component using my recipe file
    # Then my cloud component should exist
    component_group_B_cloud_name = gg_util_obj.upload_component_from_recipe(
        recipe_group_B)
    assert component_group_B_cloud_name is not None

    # Given I am revising the recipe file of a component componentGroupC
    recipe_group_C = gg_util_obj.create_recipe_file("componentGroupC")
    assert recipe_group_C is not None

    # And I update my cloud component using my recipe file
    # Then my cloud component should exist
    component_group_C_cloud_name = gg_util_obj.upload_component_from_recipe(
        recipe_group_C)
    assert component_group_C_cloud_name is not None

    # When I create a deployment configuration for deployment deploymentForGroupA and thing group GroupA with components
    #     | componentGroupA | 1.0.0 |
    # And I deploy the configuration for deployment deploymentForGroupA
    deployment_a = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(a_thing_group_name),
        [component_group_A_cloud_name], "deploymentForGroupA")["deploymentId"]

    # And I create a deployment configuration for deployment deploymentForGroupB and thing group GroupB with components
    #     | componentGroupB | 1.0.0 |
    # And I deploy the configuration for deployment deploymentForGroupB
    deployment_b = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(b_thing_group_name),
        [component_group_B_cloud_name], "deploymentForGroupB")["deploymentId"]

    # And I create a deployment configuration for deployment deploymentForGroupC and thing group GroupC with components
    #     | componentGroupC | 1.0.0 |
    # And I deploy the configuration for deployment deploymentForGroupC
    deployment_c = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(c_thing_group_name),
        [component_group_C_cloud_name], "deploymentForGroupC")["deploymentId"]

    # Then the deployment deploymentForGroupA completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_a) == "SUCCEEDED")

    # Then the deployment deploymentForGroupB completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_b) == "SUCCEEDED")

    # Then the deployment deploymentForGroupC completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_c) == "SUCCEEDED")

    # Then I can check the cli to see the component componentGroupA is listed within 5 seconds
    assert system_interface.monitor_journalctl_for_message(
        f"ggl.{component_group_A_cloud_name[0]}.service",
        "Evergreen says Hello", 5)

    # Then I can check the cli to see the component componentGroupB is listed within 5 seconds
    assert system_interface.monitor_journalctl_for_message(
        f"ggl.{component_group_B_cloud_name[0]}.service",
        "Evergreen says Hello", 5)

    # Then I can check the cli to see the component componentGroupC is listed within 5 seconds
    assert system_interface.monitor_journalctl_for_message(
        f"ggl.{component_group_C_cloud_name[0]}.service",
        "Evergreen says Hello", 5)


# Scenario: Deployment-8-T3: As a device application owner, I can remove device from thing
# group to prevent component version conflict from multiple thing group deployments
def test_Deployment_8_T3(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # Given kernel registered as a Thing with thing group GroupA
    a_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    a_thing_group_name = iot_obj.generate_thing_group_name(id)
    a_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, a_thing_group_name)
    assert a_thing_group_result is True

    # And I upload component "HelloWorld" version "1.0.0" from the local store
    # And I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_v0_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # And I upload component "HelloWorld" version "1.0.1" from the local store
    # And I ensure component "HelloWorld" version "1.0.1" exists on cloud within 60 seconds
    hello_world_v1_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.1"])

    # # Deploy conflicting version from another group, after device is removed from first group
    # # Will fail if removal from first group is not handled correctly
    # When I create a deployment configuration for deployment deployment1 and thing group GroupA with components
    #     | HelloWorld | 1.0.0 |
    # And I deploy the configuration for deployment deployment1

    deployment_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(a_thing_group_name),
        [hello_world_v0_cloud_name], "deployment1")["deploymentId"]

    # Then the deployment deployment1 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_1) == "SUCCEEDED")

    # And I can check the cli to see the component HelloWorld is listed within 30 seconds
    # And I can check the cli to see the component HelloWorld is running with version 1.0.0
    # TODO: GG-lite CLI cannot get the version yet.
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v0_cloud_name[0]) == "RUNNING"

    # When I remove the device from thing group GroupA
    assert iot_obj.remove_thing_from_thing_group(a_thing_name,
                                                 a_thing_group_name) is True

    # And I add the same device to thing group GroupB
    id = iot_obj.generate_random_id()
    b_thing_group_name = iot_obj.generate_thing_group_name(id)
    b_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, b_thing_group_name)
    assert b_thing_group_result is True

    # Wait for thing group membership changes to propagate
    sleep_with_log(30)

    # When I create a deployment configuration for deployment deployment2 and thing group GroupB with components
    #     | HelloWorld | 1.0.1 |
    # And I deploy the configuration for deployment deployment2
    deployment_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(b_thing_group_name),
        [hello_world_v1_cloud_name], "deployment2")["deploymentId"]

    # Then the deployment deployment2 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_2) == "SUCCEEDED")

    # And I can check the cli to see the component HelloWorld is listed within 30 seconds
    # And I can check the cli to see the component HelloWorld is running with version 1.0.1
    # TODO: GG-lite CLI cannot get the version yet.
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v1_cloud_name[0]) == "RUNNING"


# Scenario: Deployment-8-T4: As a device application owner, I can remove device from thing
# group to prevent component version conflict from device deployment
def test_Deployment_8_T4(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # # Deploy conflicting version via single device deployment, after device is removed from first group
    # # Will fail if removal from first group is not handled correctly
    # Given kernel registered as a Thing with thing group GroupA
    a_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    a_thing_group_name = iot_obj.generate_thing_group_name(id)
    a_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, a_thing_group_name)
    assert a_thing_group_result is True

    # And I upload component "HelloWorld" version "1.0.0" from the local store
    # And I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_v0_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])

    # And I upload component "HelloWorld" version "1.0.1" from the local store
    # And I ensure component "HelloWorld" version "1.0.1" exists on cloud within 60 seconds
    hello_world_v1_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.1"])

    # When I create a deployment configuration for deployment deployment1 and thing group GroupA with components
    #     | HelloWorld | 1.0.0 |
    # And I deploy the configuration for deployment deployment1

    deployment_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(a_thing_group_name),
        [hello_world_v0_cloud_name], "deployment1")["deploymentId"]
    assert deployment_1 is not None

    # Then the deployment deployment1 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_1) == "SUCCEEDED")

    # And I can check the cli to see the component HelloWorld is listed within 30 seconds
    # And I can check the cli to see the component HelloWorld is running with version 1.0.0
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v0_cloud_name[0]) == "RUNNING"

    # When I remove the device from thing group GroupA
    assert iot_obj.remove_thing_from_thing_group(a_thing_name,
                                                 a_thing_group_name) is True

    # And I add the same device to thing group GroupB
    id = iot_obj.generate_random_id()
    b_thing_group_name = iot_obj.generate_thing_group_name(id)
    b_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, b_thing_group_name)
    assert b_thing_group_result is True

    # And I create a device deployment configuration for deployment deployment2 with components
    #     | HelloWorld | 1.0.1 |
    # And I deploy the configuration for deployment deployment2
    deployment_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(b_thing_group_name),
        [hello_world_v1_cloud_name], "deployment2")["deploymentId"]
    assert deployment_2 is not None

    # Then the status of single device deployment deployment2 reaches COMPLETED within 300 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        300, deployment_2) == "SUCCEEDED")

    # And I can check the cli to see the component HelloWorld is listed within 30 seconds
    # And I can check the cli to see the component HelloWorld is running with version 1.0.1
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v1_cloud_name[0]) == "RUNNING"


# Scenario: Deployment-8-T5: As a device application owner, I can remove device from thing
# group to prevent dependency conflict from multiple thing group deployments
def test_Deployment_8_T5(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                         system_interface: SystemInterface):
    # # Deploy components with conflicting dependency version from another group, after device
    # is removed from first group
    # # Will fail if removal from first group is not handled correctly
    # # A depends on HW-1.0.0
    # Given kernel registered as a Thing with thing group GroupA
    a_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    a_thing_group_name = iot_obj.generate_thing_group_name(id)
    a_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, a_thing_group_name)
    assert a_thing_group_result is True

    # And I upload component "HelloWorld" version "1.0.0" from the local store
    # And I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    hello_world_v0_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0"])
    assert hello_world_v0_cloud_name is not None

    # And I upload component "HelloWorld" version "1.0.1" from the local store
    # And I ensure component "HelloWorld" version "1.0.1" exists on cloud within 60 seconds
    hello_world_v1_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.1"])
    assert hello_world_v1_cloud_name is not None

    # Given I upload component "DependsHelloWorldA" version "1.0.0" from the local store
    # And I ensure component "DependsHelloWorldA" version "1.0.0" exists on cloud within 60 seconds
    depends_hello_world_a_cloud_name = gg_util_obj.upload_component_with_version_and_deps(
        "DependsHelloWorldA", "1.0.0",
        [("_HelloWorld_", hello_world_v0_cloud_name.name)])
    assert depends_hello_world_a_cloud_name is not None

    # # B depends on HW-1.0.1
    # Given I upload component "DependsHelloWorldB" version "1.0.0" from the local store
    # And I ensure component "DependsHelloWorldB" version "1.0.0" exists on cloud within 60 seconds
    depends_hello_world_b_cloud_name = gg_util_obj.upload_component_with_version_and_deps(
        "DependsHelloWorldB", "1.0.0",
        [("_HelloWorld_", hello_world_v1_cloud_name.name)])
    assert depends_hello_world_b_cloud_name is not None

    # When I create a deployment configuration for deployment deployment1 and thing group GroupA with components
    #     | DependsHelloWorldA | 1.0.0 |
    # And I deploy the configuration for deployment deployment1
    deployment_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(a_thing_group_name),
        [depends_hello_world_a_cloud_name], "deployment1")["deploymentId"]
    assert deployment_1 is not None

    # Then the deployment deployment1 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_1) == "SUCCEEDED")

    # And I can check the cli to see the component DependsHelloWorldA is listed within 30 seconds
    # And I can check the cli to see the component DependsHelloWorldA is running with version 1.0.0
    assert system_interface.check_systemctl_status_for_component(
        depends_hello_world_a_cloud_name[0]) == "RUNNING"

    # And I can check the cli to see the component HelloWorld is running with version 1.0.0
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v0_cloud_name[0]) == "RUNNING"

    # When I remove the device from thing group GroupA
    assert iot_obj.remove_thing_from_thing_group(a_thing_name,
                                                 a_thing_group_name) is True

    # And I add the same device to thing group GroupB
    id = iot_obj.generate_random_id()
    b_thing_group_name = iot_obj.generate_thing_group_name(id)
    b_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, b_thing_group_name)
    assert b_thing_group_result is True

    # When I create a deployment configuration for deployment deployment2 and thing group GroupB with components
    #     | DependsHelloWorldB | 1.0.0 |
    # And I deploy the configuration for deployment deployment2
    deployment_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(b_thing_group_name),
        [depends_hello_world_b_cloud_name], "deployment2")["deploymentId"]
    assert deployment_2 is not None

    # Then the deployment deployment2 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_2) == "SUCCEEDED")

    # And I can check the cli to see the component DependsHelloWorldB is listed within 30 seconds
    # And I can check the cli to see the component DependsHelloWorldB is running with version 1.0.0
    assert system_interface.check_systemctl_status_for_component(
        depends_hello_world_b_cloud_name[0]) == "RUNNING"

    # And I can check the cli to see the component HelloWorld is running with version 1.0.1
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v1_cloud_name[0]) == "RUNNING"

    # And I can check the cli to see the component DependsHelloWorldA is not listed
    assert system_interface.check_systemctl_status_for_component(
        depends_hello_world_a_cloud_name[0]) == "NOT_RUNNING"
    assert system_interface.check_systemctl_status_for_component(
        hello_world_v0_cloud_name[0]) == "NOT_RUNNING"


# Scenario: Deployment-8-T8-multigroup: As a device application owner, I can deploy a component to two thing groups with different compatible version requirements
# and Greengrass successfully deploys the version that satisfies both
def test_Deployment_8_T8_multigroup(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                                    system_interface: SystemInterface):
    # # HelloWorld version 1.0.0 and 1.0.1 are uploaded in the scenario background
    # Given kernel registered as a Thing with thing group GroupA
    a_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    a_thing_group_name = iot_obj.generate_thing_group_name(id)
    a_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, a_thing_group_name)
    assert a_thing_group_result is True

    # And I upload component "HelloWorld" version "1.0.0" from the local store
    # And I upload component "HelloWorld" version "1.0.1" from the local store
    # And I upload component "HelloWorld" version "1.0.2" from the local store
    # And I ensure component "HelloWorld" version "1.0.0" exists on cloud within 60 seconds
    # And I ensure component "HelloWorld" version "1.0.1" exists on cloud within 60 seconds
    # And I ensure component "HelloWorld" version "1.0.2" exists on cloud within 60 seconds
    hello_world_cloud_name = gg_util_obj.upload_component_with_versions(
        "HelloWorld", ["1.0.0", "1.0.1", "1.0.2"])
    assert hello_world_cloud_name is not None

    # Given I upload component "DependsHelloWorldB" version "1.0.0" from the local store
    # And I ensure component "DependsHelloWorldB" version "1.0.0" exists on cloud within 60 seconds
    depends_hello_world_b_cloud_name = gg_util_obj.upload_component_with_version_and_deps(
        "DependsHelloWorldB", "1.0.0",
        [("_HelloWorld_", hello_world_cloud_name[0])])
    assert depends_hello_world_b_cloud_name is not None

    # Given I upload component "DependsHelloWorldC" version "1.0.0" from the local store
    # And I ensure component "DependsHelloWorldC" version "1.0.0" exists on cloud within 60 seconds
    depends_hello_world_c_cloud_name = gg_util_obj.upload_component_with_version_and_deps(
        "DependsHelloWorldC", "1.0.0",
        [("_HelloWorld_", hello_world_cloud_name[0])])
    assert depends_hello_world_c_cloud_name is not None

    # # DependsHelloWorldC depends on HelloWorld >1.0.0
    # # deployment to GroupA should resolve to the latest version HellowWorld 1.0.2
    # When I create a deployment configuration for deployment deployment1 and thing group GroupA with components
    #     | DependsHelloWorldC | 1.0.0 |
    # And I deploy the configuration for deployment deployment1
    deployment_1 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(a_thing_group_name),
        [depends_hello_world_c_cloud_name], "deployment1")["deploymentId"]
    assert deployment_1 is not None

    # Then the deployment deployment1 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_1) == "SUCCEEDED")

    # And I can check the cli to see the component DependsHelloWorldC is listed within 30 seconds
    # And I can check the cli to see the component DependsHelloWorldC is running with version 1.0.0
    assert system_interface.check_systemctl_status_for_component(
        depends_hello_world_c_cloud_name[0]) == "RUNNING"

    # And I can check the cli to see the component HelloWorld is running with version 1.0.2
    assert system_interface.check_systemctl_status_for_component(
        hello_world_cloud_name[0]) == "RUNNING"

    # And I add the device to thing group GroupB
    id = iot_obj.generate_random_id()
    b_thing_group_name = iot_obj.generate_thing_group_name(id)
    b_thing_group_result = iot_obj.add_thing_to_thing_group(
        a_thing_name, b_thing_group_name)
    assert b_thing_group_result is True

    # # DependsHelloWorldB depends on HellowWorld 1.0.1
    # # deployment to GroupB should resolve to HellowWorld 1.0.1 which satisfies constraints for both GroupA and GroupB
    # When I create a deployment configuration for deployment deployment2 and thing group GroupB with components
    #     | DependsHelloWorldB | 1.0.0 |
    # And I deploy the configuration for deployment deployment2
    deployment_2 = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(b_thing_group_name),
        [depends_hello_world_b_cloud_name], "deployment2")["deploymentId"]
    assert deployment_2 is not None

    # Then the deployment deployment2 completes with SUCCEEDED within 240 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_2) == "SUCCEEDED")

    # And I can check the cli to see the component DependsHelloWorldB is listed within 30 seconds
    # And I can check the cli to see the component DependsHelloWorldB is running with version 1.0.0
    assert system_interface.check_systemctl_status_for_component(
        depends_hello_world_b_cloud_name[0]) == "RUNNING"

    # And I can check the cli to see the component HelloWorld is running with version 1.0.1
    assert system_interface.check_systemctl_status_for_component(
        hello_world_cloud_name[0]) == "RUNNING"


# Scenario: Deployment-12-T4: As a device application owner if I modify the IoT credential endpoint
# to a bad value in a deployment, then the deployment fails.
@mark.skip(
    reason=
    "TODO: GG Lite doesn't support merge config for values used by nucleus like the data and iot endpoint."
)
def test_Deployment_12_T4():
    # And I create an empty deployment configuration for deployment ChangeEndpoint
    # And I update the deployment configuration ChangeEndpoint, setting the component "aws.greengrass.Nucleus" version "LATEST" configuration:
    #             """
    #             {
    #             "MERGE": {
    #                 "iotCredEndpoint": "invalidEndpoint.amazonaws.com"
    #             }
    #             }
    #             """
    # And I deploy the configuration for deployment ChangeEndpoint
    # And the deployment ChangeEndpoint completes with FAILED within 200 seconds
    pass


# Scenario: Deployment-12-T5: As a device application owner if I modify the IoT data endpoint to a bad
# value in a deployment, then the deployment fails.
@mark.skip(
    reason=
    "TODO: GG Lite doesn't support merge config for values used by nucleus like the data and iot endpoint."
)
def test_Deployment_12_T5():
    # And I create an empty deployment configuration for deployment ChangeEndpoint
    # And I update the deployment configuration ChangeEndpoint, setting the component "aws.greengrass.Nucleus" version "LATEST" configuration:
    #             """
    #             {
    #             "MERGE": {
    #                 "iotDataEndpoint": "invalidEndpoint.amazonaws.com"
    #             }
    #             }
    #             """
    # And I deploy the configuration for deployment ChangeEndpoint
    # And the deployment ChangeEndpoint completes with FAILED within 200 seconds
    pass


# ==============================================================================
# Deployment-19: --group-name and --remove-component for local deployments
# ==============================================================================


# Scenario: Deployment-19-T1: As a device application owner, I can remove a locally deployed
# component from the default LOCAL_DEPLOYMENTS group.
def test_Deployment_19_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"

    # Deploy SampleComponentWithConfiguration locally (default group)
    assert gg_util_obj.create_local_deployment(
        None, component_recipe_dir, "SampleComponentWithConfiguration=1.0.0")

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING"

    # Remove SampleComponentWithConfiguration from default group
    assert gg_util_obj.create_local_deployment(
        None,
        None,
        None,
        remove_components=["SampleComponentWithConfiguration"])

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "NOT_RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "NOT_RUNNING"


# Scenario: Deployment-19-T2: As a device application owner, I can deploy a component to a
# named group via local deployment.
def test_Deployment_19_T2(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    thing_name = iot_obj.thing_name
    group_name = iot_obj.generate_thing_group_name(iot_obj.generate_random_id())
    assert iot_obj.add_thing_to_thing_group(thing_name, group_name) is True

    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"

    # Deploy SampleComponentWithConfiguration to a named group
    assert gg_util_obj.create_local_deployment(
        None,
        component_recipe_dir,
        "SampleComponentWithConfiguration=1.0.0",
        group_name=group_name)

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING"


# Scenario: Deployment-19-T3: As a device application owner, I can remove a component from a
# named group and it gets removed when no other group has it.
def test_Deployment_19_T3(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    thing_name = iot_obj.thing_name
    group_name = iot_obj.generate_thing_group_name(iot_obj.generate_random_id())
    assert iot_obj.add_thing_to_thing_group(thing_name, group_name) is True

    component_recipe_dir = "./components/SampleComponentWithConfiguration/1.0.0/recipe/"

    # Deploy SampleComponentWithConfiguration to a named group
    assert gg_util_obj.create_local_deployment(
        None,
        component_recipe_dir,
        "SampleComponentWithConfiguration=1.0.0",
        group_name=group_name)

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "RUNNING"

    # Remove SampleComponentWithConfiguration from the named group — should stop since no other group has it
    assert gg_util_obj.create_local_deployment(
        None,
        None,
        None,
        group_name=group_name,
        remove_components=["SampleComponentWithConfiguration"])

    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "SampleComponentWithConfiguration") == "NOT_RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert system_interface.check_systemctl_status_for_component(
        "SampleComponentWithConfiguration") == "NOT_RUNNING"


# ==============================================================================
# Deployment-20: IoT endpoint switch
# ==============================================================================


def _get_destination_region(source_region: str) -> str:
    """Return a region different from the source for endpoint switch
    tests. The endpoint switch deploys new IoT endpoints in a
    different region, so the destination must differ from the
    source region provided via the --region CLI parameter."""
    return ("us-west-2" if source_region == "us-east-1" else "us-east-1")


def _create_endpoint_switch_deployment(
    source_gg_util_obj: GGTestUtils,
    thing_group_arn: str,
    thing_name: str,
    merge_config: dict,
    deployment_name: str = "EndpointSwitchDeployment",
) -> str:
    """Upload NucleusLite component and deploy with the given
    merge_config to the specified thing group. Returns deployment
    ID."""
    version = source_gg_util_obj.create_nucleus_lite_component(thing_name)

    component = ComponentDeploymentInfo(
        name="aws.greengrass.NucleusLite",
        versions=[version],
        merge_config=merge_config,
    )
    result = source_gg_util_obj.create_deployment(
        thingArn=thing_group_arn,
        component_list=[component],
        deployment_name=deployment_name,
    )
    assert result["deploymentId"] is not None
    return result["deploymentId"]


# Scenario: Deployment-20-T1: Endpoint switch validation and
# pre-flight failures. Deploys invalid endpoint configurations and
# verifies each is rejected without modifying device state.
#   - Invalid IoT data endpoint → FAILED
#   - Invalid IoT credential endpoint → FAILED
#   - Region mismatch (endpoint URL region != awsRegion) → FAILED
#   - Unreachable endpoint (valid URL, cert not registered) → FAILED
def test_Deployment_20_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    thing_group_name = iot_obj.generate_thing_group_name(id)
    assert iot_obj.add_thing_to_thing_group(thing_name,
                                            thing_group_name) is True

    dest_region = _get_destination_region(gg_util_obj.aws_region)
    thing_group_arn = gg_util_obj.get_thing_group_arn(thing_group_name)
    source_endpoints = iot_obj.get_iot_endpoints()

    # T1a: Invalid IoT data endpoint
    deployment_id = _create_endpoint_switch_deployment(
        source_gg_util_obj=gg_util_obj,
        thing_group_arn=thing_group_arn,
        thing_name=thing_name,
        merge_config={
            "iotDataEndpoint": "invalidEndpoint",
            "iotCredEndpoint": source_endpoints["iotCredEndpoint"],
            "awsRegion": gg_util_obj.aws_region,
        },
        deployment_name="EndpointSwitch_InvalidDataEndpoint",
    )
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")

    # T1b: Invalid IoT credential endpoint
    deployment_id = _create_endpoint_switch_deployment(
        source_gg_util_obj=gg_util_obj,
        thing_group_arn=thing_group_arn,
        thing_name=thing_name,
        merge_config={
            "iotDataEndpoint": source_endpoints["iotDataEndpoint"],
            "iotCredEndpoint": "invalidEndpoint",
            "awsRegion": gg_util_obj.aws_region,
        },
        deployment_name="EndpointSwitch_InvalidCredEndpoint",
    )
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")

    # T1c: Region mismatch — endpoint URLs contain destination
    # region but awsRegion is set to source region
    dest_iot_obj = IoTUtils(dest_region)
    dest_endpoints = dest_iot_obj.get_iot_endpoints()
    deployment_id = _create_endpoint_switch_deployment(
        source_gg_util_obj=gg_util_obj,
        thing_group_arn=thing_group_arn,
        thing_name=thing_name,
        merge_config={
            "iotDataEndpoint": dest_endpoints["iotDataEndpoint"],
            "iotCredEndpoint": dest_endpoints["iotCredEndpoint"],
            "awsRegion": gg_util_obj.aws_region,
        },
        deployment_name="EndpointSwitch_RegionMismatch",
    )
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")

    # T1d: Unreachable endpoint — syntactically valid but device
    # cert is not registered at this endpoint
    unreachable_data_ep = (f"abcde-ats.iot.{dest_region}.amazonaws.com")
    unreachable_cred_ep = (f"abcde.credentials.iot.{dest_region}.amazonaws.com")
    deployment_id = _create_endpoint_switch_deployment(
        source_gg_util_obj=gg_util_obj,
        thing_group_arn=thing_group_arn,
        thing_name=thing_name,
        merge_config={
            "iotDataEndpoint": unreachable_data_ep,
            "iotCredEndpoint": unreachable_cred_ep,
            "awsRegion": dest_region,
        },
        deployment_name="EndpointSwitch_UnreachableEndpoint",
    )
    # Device MQTT connectivity check timeout is 60s; allow overhead
    # for cloud propagation and polling
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "FAILED")


# Scenario: Deployment-20-T2: Happy path — full endpoint switch.
# Provisions IoT resources in the destination region, deploys the
# destination endpoints, and verifies the device connects to the
# destination region.
def test_Deployment_20_T2(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    thing_group_name = iot_obj.generate_thing_group_name(id)
    assert iot_obj.add_thing_to_thing_group(thing_name,
                                            thing_group_name) is True

    dest_region = _get_destination_region(gg_util_obj.aws_region)

    # Read the device certificate PEM from the setup data file
    with open(JSON_FILE, 'r') as f:
        setup_data = json.load(f)
    cert_pem = setup_data['DEVICE_CERT']

    # Provision IoT resources in the destination region
    dest_role_alias = "ggl-uat-role-alias-dest"
    dest_iot_obj = IoTUtils(dest_region, thing_name=thing_name)
    try:
        dest_iot_obj.provision_for_endpoint_switch(
            cert_pem, role_alias_name=dest_role_alias)
        dest_endpoints = dest_iot_obj.get_iot_endpoints()

        # Deploy the destination region endpoints
        thing_group_arn = gg_util_obj.get_thing_group_arn(thing_group_name)
        deployment_id = _create_endpoint_switch_deployment(
            source_gg_util_obj=gg_util_obj,
            thing_group_arn=thing_group_arn,
            thing_name=thing_name,
            merge_config={
                "iotDataEndpoint": dest_endpoints["iotDataEndpoint"],
                "iotCredEndpoint": dest_endpoints["iotCredEndpoint"],
                "iotRoleAlias": dest_role_alias,
                "awsRegion": dest_region,
            },
            deployment_name="EndpointSwitch_HappyPath",
        )
        assert (gg_util_obj.wait_for_iot_job_status(180, deployment_id,
                                                    thing_name) == "SUCCEEDED")

        # Wait for core device registration in destination region
        dest_gg_util_obj = GGTestUtils(gg_util_obj.aws_account,
                                       gg_util_obj.s3_artifact_bucket,
                                       dest_region, gg_util_obj.cli_bin_path)
        dest_gg_util_obj.wait_ggcore_device_status(60,
                                                   None,
                                                   "HEALTHY",
                                                   thing_name=thing_name)
    finally:
        # Core device deletion fails if triggered immediately after
        # registration due to a race condition. Sleep before cleanup
        # to allow registration to complete.
        sleep_with_log(5)
        dest_iot_obj.clean_up()


# Scenario: Deployment-20-T3: Endpoint switch TES cascade.
# Deploys TesCredentialVerifier (HARD dep on TES), verifies it prints
# source credentials, performs endpoint switch, and verifies the
# component prints destination credentials after the cascade restart.
def test_Deployment_20_T3(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    thing_group_name = iot_obj.generate_thing_group_name(id)
    assert iot_obj.add_thing_to_thing_group(thing_name,
                                            thing_group_name) is True

    source_region = gg_util_obj.aws_region
    dest_region = _get_destination_region(source_region)

    # Read the device certificate PEM from the setup data file
    with open(JSON_FILE, 'r') as f:
        setup_data = json.load(f)
    cert_pem = setup_data['DEVICE_CERT']

    # Provision IoT resources in the destination region with distinct role
    dest_role_alias = "ggl-uat-role-alias-dest"
    dest_iot_obj = IoTUtils(dest_region, thing_name=thing_name)
    try:
        dest_iot_obj.provision_for_endpoint_switch(
            cert_pem,
            role_alias_name=dest_role_alias,
            role_name="ggl-uat-role-dest")

        # Deploy TesCredentialVerifier alongside NucleusLite in source
        thing_group_arn = gg_util_obj.get_thing_group_arn(thing_group_name)
        verifier_info = gg_util_obj.upload_component_with_versions(
            "TesCredentialVerifier", ["1.0.0"])
        sleep_with_log(5, "waiting for component to be DEPLOYABLE")

        nucleus_version = gg_util_obj.create_nucleus_lite_component(thing_name)

        nucleus_component = ComponentDeploymentInfo(
            name="aws.greengrass.NucleusLite",
            versions=[nucleus_version],
            merge_config=None,
        )
        result = gg_util_obj.create_deployment(
            thingArn=thing_group_arn,
            component_list=[nucleus_component, verifier_info],
            deployment_name="TesCredentialVerifier_InitialDeploy",
        )
        deployment_id = result["deploymentId"]
        assert deployment_id is not None
        assert (gg_util_obj.wait_for_deployment_till_timeout(
            180, deployment_id) == "SUCCEEDED")

        # Verify component prints source credentials
        service_name = f"ggl.{verifier_info.name}.service"
        assert (system_interface.monitor_journalctl_for_message(service_name,
                                                                "ggl-uat-role/",
                                                                timeout=60)
                is True)
        assert (system_interface.monitor_journalctl_for_message(
            service_name, f".iot.{source_region}.", timeout=30) is True)

        # Perform endpoint switch deployment
        dest_endpoints = dest_iot_obj.get_iot_endpoints()
        deployment_id = _create_endpoint_switch_deployment(
            source_gg_util_obj=gg_util_obj,
            thing_group_arn=thing_group_arn,
            thing_name=thing_name,
            merge_config={
                "iotDataEndpoint": dest_endpoints["iotDataEndpoint"],
                "iotCredEndpoint": dest_endpoints["iotCredEndpoint"],
                "iotRoleAlias": dest_role_alias,
                "awsRegion": dest_region,
            },
            deployment_name="EndpointSwitch_TesCascade",
        )
        assert (gg_util_obj.wait_for_iot_job_status(180, deployment_id,
                                                    thing_name) == "SUCCEEDED")

        # Verify component prints destination credentials after cascade
        assert (system_interface.monitor_journalctl_for_message(
            service_name, "ggl-uat-role-dest/", timeout=60) is True)
        assert (system_interface.monitor_journalctl_for_message(
            service_name, f".iot.{dest_region}.", timeout=30) is True)
    finally:
        sleep_with_log(5)
        dest_iot_obj.clean_up()


# Scenario: Deployment-21-T1: When a configuration update is deployed to a component,
# the component is redeployed; its lifecycle steps are re-run as part of the deployment.
def test_Deployment_21_T1(iot_obj: IoTUtils, gg_util_obj: GGTestUtils,
                          system_interface: SystemInterface):
    # Set up thing group
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    assert iot_obj.add_thing_to_thing_group(new_thing_name,
                                            new_thing_group_name) is True

    # Upload and deploy SampleComponentWithConfiguration with default config
    component_info = gg_util_obj.upload_component_with_versions(
        "SampleComponentWithConfiguration", ["1.0.0"])
    sleep_with_log(5)

    thing_group_arn = gg_util_obj.get_thing_group_arn(new_thing_group_name)
    deployment_id = gg_util_obj.create_deployment(
        thing_group_arn, [component_info], "InitialDeployment")["deploymentId"]
    assert deployment_id is not None
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "SUCCEEDED")

    # Verify component is running with default config value
    service_name = "ggl." + component_info.name + ".service"
    assert (system_interface.monitor_journalctl_for_message(
        service_name,
        "running generic sample with version 1.0.0 with configuration value MyConfigDefaultValue",
        timeout=30) is True)

    # Deploy a configuration update to the same component
    updated_component = ComponentDeploymentInfo(
        name=component_info.name,
        versions=["1.0.0"],
        merge_config={"MyConfigKey": "UpdatedConfigValue"},
    )
    deployment_id_2 = gg_util_obj.create_deployment(
        thing_group_arn, [updated_component],
        "ConfigUpdateDeployment")["deploymentId"]
    assert deployment_id_2 is not None
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        240, deployment_id_2) == "SUCCEEDED")

    # Verify the component was redeployed: run lifecycle re-executed with new config
    assert (system_interface.monitor_journalctl_for_message(
        service_name,
        "running generic sample with version 1.0.0 with configuration value UpdatedConfigValue",
        timeout=30) is True)


# Scenario: As a developer, I can locally deploy a component whose recipe is
# close to the 16 KB recipe quota.
def test_Deployment_large_recipe_local(iot_obj: IoTUtils,
                                       gg_util_obj: GGTestUtils,
                                       system_interface: SystemInterface):
    # When I install the component LargeRecipe version 1.0.0 from local store
    component_recipe_dir = "./components/LargeRecipe/1.0.0/recipe/"
    assert (gg_util_obj.create_local_deployment(None, component_recipe_dir,
                                                "LargeRecipe=1.0.0"))

    # Then I can check LargeRecipe is in state RUNNING within 180 seconds
    timeout = 180
    while timeout > 0:
        if system_interface.check_systemctl_status_for_component(
                "LargeRecipe") == "RUNNING":
            break
        sleep_with_log(1)
        timeout -= 1
    assert (system_interface.check_systemctl_status_for_component("LargeRecipe")
            == "RUNNING")


# Scenario: As a device application owner, I can deploy a component whose
# recipe is close to the 16 KB recipe quota from the cloud.
def test_Deployment_large_recipe_cloud(iot_obj: IoTUtils,
                                       gg_util_obj: GGTestUtils,
                                       system_interface: SystemInterface):
    # Get an auto generated thing group to which the thing is added.
    new_thing_name = iot_obj.thing_name
    id = iot_obj.generate_random_id()
    new_thing_group_name = iot_obj.generate_thing_group_name(id)
    assert iot_obj.add_thing_to_thing_group(new_thing_name,
                                            new_thing_group_name) is True

    # I upload component "LargeRecipe" version "1.0.0" from the local store
    component_info = gg_util_obj.upload_component_with_versions(
        "LargeRecipe", ["1.0.0"])
    assert component_info is not None

    # Give 5 sec for cloud to make the component "DEPLOYABLE"
    sleep_with_log(5)

    # When I deploy LargeRecipe 1.0.0 to the thing group
    deployment_id = gg_util_obj.create_deployment(
        gg_util_obj.get_thing_group_arn(new_thing_group_name), [component_info],
        "LargeRecipeDeployment")["deploymentId"]
    assert deployment_id is not None

    # Then the deployment completes with SUCCEEDED within 180 seconds
    assert (gg_util_obj.wait_for_deployment_till_timeout(
        180, deployment_id) == "SUCCEEDED")

    # And LargeRecipe is RUNNING
    assert (system_interface.check_systemctl_status_for_component(
        component_info.name) == "RUNNING")
